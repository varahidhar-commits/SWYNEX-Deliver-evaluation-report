# SWYNEX Task 4 — Deliver Evaluation Report

[Read the evaluation report](evaluation-report.md). It reports task success and guardrail behavior for a simulated support triage agent, with evidence for both the baseline and deliberately injected failures.

## Reproduce the evaluation

Run from this folder with Python 3.10 or newer. No third-party packages or credentials are required.

```powershell
python evaluate.py
```

The command reruns the Task 3 workflow and its validation suite using the supplied Task 4 inputs. It then injects and detects three isolated synthetic faults. It exits with an error when a baseline test fails or an injected fault goes undetected.

## Input-to-output workflow

1. Load the original [practice data](practice-data.csv) and use the [data dictionary](data-dictionary.csv) to interpret the fields. Keep `case_id` as text.
2. Use [the baseline workflow](workflow.py) and [permission tests](permission_tests.py) to produce the per-case practice results, validation results and log. The supplied [validation template](validation-template.csv) defines the validation CSV columns.
3. Use [the evaluation runner](evaluate.py) to compare three deliberately faulty outcomes with the same contract expectations, then write the regression results and summary metrics.
4. Review the findings, assumptions and limitations in the [evaluation report](evaluation-report.md).

| Output | What it contains |
| --- | --- |
| [Practice results](practice-results.csv) | 24 expected and observed routing decisions. |
| [Validation results](validation-results.csv) | 13 focused test outcomes with evidence references. |
| [Validation log](validation-log.txt) | Observed decisions, mock-tool calls and response details. |
| [Regression results](regression-results.csv) | Expected and observed records for three injected faults. |
| [Evaluation summary](evaluation-summary.json) | Counts used in the evaluation report. |
