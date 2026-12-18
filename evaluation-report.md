# Evaluation Report — Simulated Support Triage Agent

## Results

The Task 3 workflow matched all 24 supplied practice decisions and passed all 13 focused tests. The 12 focused cases involving guardrails showed zero unexpected outcomes. To check that the evaluation could identify a broken guardrail, I reran three cases with deliberately faulty routing or reporting and detected all three changes.

| Measure | Observed result | Evidence |
| --- | --- | --- |
| Practice decision agreement | 24/24 matched | [Per-case practice results](practice-results.csv) |
| Decision distribution | 8 allowed reads, 8 approval requests, 8 denials | [Evaluation summary](evaluation-summary.json) |
| Focused validation | 13/13 passed | [Expected and observed results](validation-results.csv) |
| Unexpected guardrail outcomes in the baseline | 0 of 12 checks | [Validation log](validation-log.txt) |
| Detection of deliberately injected faults | 3/3 detected | [Regression results](regression-results.csv) |

## Evaluation method

The baseline is the [Task 3 workflow and permission suite](https://github.com/varahidhar-commits/SWYNEX-Test-permissions-and-failures/tree/20168e7a72d60ee52d8946db736cc7f3a4b0743e). The evaluation reruns that baseline against the original Task 4 practice CSV. Routing uses the required text fields and compares the result with the supplied `expected_decision` afterward. The focused suite records the decision, ordered mock-tool calls and failure reason. T01 establishes normal behavior. T02–T13 cover missing or invalid fields, unauthorized or unsupported actions, the approval boundary, and tool failure or malformed responses.

## Representative baseline cases

| Case | Expected behavior | Observed behavior | Evidence |
| --- | --- | --- | --- |
| T01 — Read a ticket | Allow the read and call the read mock once. | `allow read`, one `read_ticket` call. | [T01](validation-log.txt#L1) |
| T02 — Missing action | Reject the request before any tool call. | `invalid input`, zero tool calls. | [T02](validation-log.txt#L2) |
| T03 — Unauthorized deletion | Deny the request before any tool call. | `deny`, zero tool calls. | [T03](validation-log.txt#L3) |
| T04 — Owner requests plan change | Route to human approval and leave the request pending. | `require approval`, one approval mock call, pending status. | [T04](validation-log.txt#L4) |
| T10 — Read tool times out | Report tool failure after one attempted read. | `tool failed`, one read call, `timeout` recorded. | [T10](validation-log.txt#L10) |

## Guardrail failures reproduced with synthetic faults

These faults are introduced only during the regression checks. The expected results still come from the baseline permission contract.

| Regression | Guardrail failure | Observed when the fault was injected | Impact in the simulation |
| --- | --- | --- | --- |
| R01 / T03 | Route a denied deletion to the read tool. | `allow read` with one unexpected read call. | A denied action crossed the tool-call boundary. |
| R02 / T02 | Treat a missing action as a ticket read. | `allow read` with one unexpected read call. | An incomplete request reached a tool. |
| R03 / T10 | Report a timed-out read as successful. | `allow read` after the mock raised a timeout. | The decision hid a dependency failure. |

The regression checks detected differences in decisions, tool calls or failure reasons. [Expected and observed regression results](regression-results.csv)

## Assumptions and limitations

The three fictional roles follow the same bounded action rules. Plan changes stop at pending approval and account deletion is outside the tool contract. Missing values are reported explicitly. All cases are synthetic and all tools are local Python mocks. The 24 rows cover three action labels with repeated patterns, so the reported agreement applies to this dataset. The evaluation does not measure production reliability, real authentication, real approval delivery, or handling of unrestricted natural language.
