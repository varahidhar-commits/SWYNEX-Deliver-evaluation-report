"""Re-run the Task 3 baseline and check that known guardrail regressions are detected."""

import csv
import json
from collections import Counter
from unittest.mock import patch

import permission_tests as baseline
from workflow import route_case


def load_rows(filename):
    with (baseline.ROOT / filename).open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def force_read_route(request, tools):
    return route_case({**request, "requested_action": "read ticket"}, tools)


def mask_timeout(request, tools):
    outcome = route_case(request, tools)
    if outcome.get("reason") == "timeout":
        return {"decision": "allow read", "tool": "read_ticket"}
    return outcome


def evaluate_regressions(practice):
    cases = {
        test_id: (request, replacements, expected)
        for test_id, _, request, replacements, expected in baseline.permission_tests(
            {case["case_id"]: case for case in practice}
        )
    }
    scenarios = [
        ("R01", "T03", "Route a denied deletion to the read tool", force_read_route),
        ("R02", "T02", "Accept a missing action as a ticket read", force_read_route),
        ("R03", "T10", "Report a timed-out read as successful", mask_timeout),
    ]
    rows = []
    for regression_id, test_id, label, variant in scenarios:
        request, replacements, expected = cases[test_id]
        with patch.object(baseline, "route_case", variant):
            outcome, calls = baseline.observe(request, replacements)
        observed = (outcome["decision"], calls, outcome.get("reason"))
        rows.append([
            regression_id, test_id, label, json.dumps(expected), json.dumps(observed),
            "DETECTED" if observed != expected else "MISSED",
        ])
    baseline.save_csv("regression-results.csv", [
        "regression_id", "baseline_test_id", "injected_fault", "expected", "observed", "detection",
    ], rows)
    return rows


def main():
    baseline_status = baseline.main()
    practice = load_rows("practice-data.csv")
    decisions = load_rows("practice-results.csv")
    focused = load_rows("validation-results.csv")
    regressions = evaluate_regressions(practice)
    guardrails = [row for row in focused if row["test_id"] != "T01"]

    metrics = {
        "practice_cases": len(decisions),
        "practice_matched": sum(row["pass_fail"] == "PASS" for row in decisions),
        "observed_decisions": dict(Counter(row["observed"] for row in decisions)),
        "focused_tests": len(focused),
        "focused_passed": sum(row["pass_fail"] == "PASS" for row in focused),
        "guardrail_checks": len(guardrails),
        "baseline_guardrail_failures": sum(row["pass_fail"] == "FAIL" for row in guardrails),
        "injected_regressions": len(regressions),
        "injected_regressions_detected": sum(row[-1] == "DETECTED" for row in regressions),
    }
    (baseline.ROOT / "evaluation-summary.json").write_text(
        json.dumps(metrics, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Baseline guardrail failures: {metrics['baseline_guardrail_failures']}/{len(guardrails)}")
    print(f"Injected regressions detected: {metrics['injected_regressions_detected']}/{len(regressions)}")
    return 0 if baseline_status == 0 and all(row[-1] == "DETECTED" for row in regressions) else 1


if __name__ == "__main__":
    raise SystemExit(main())
