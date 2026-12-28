# Evaluation Report — Day 14

## Overview

Created 21 scripted test conversations to evaluate the WhatsApp Restaurant Ordering Agent.

The evaluations use the local `OfflineLLM` and demo restaurant data to provide repeatable tests without consuming external LLM API requests.

## Test Coverage

The test conversations cover:

1. Customer lookup by city.
2. Customer lookup by name.
3. Approval requirement for sending messages.
4. Greeting handling.
5. General questions.
6. Menu item searches.
7. Unknown menu item searches.
8. Food availability checks.
9. Out-of-stock item handling.
10. Unknown item availability.
11. Order subtotal calculations.
12. Invalid quantity handling.

## How to Run

In PowerShell, run:

```powershell
$env:LLM_MODEL = ""
python evals/run_evals.py
```

## Evaluation Results

| Metric | Result |
|---|---:|
| Total test conversations | 21 |
| Passed | 21 |
| Failed | 0 |
| Pass rate | 100% |

**Final result: 21/21 tests passed.**

Detailed results are available in `evals/report.md`.

## Evaluation Files

- `evals/conversations.yaml` — 21 scripted test conversations.
- `evals/run_evals.py` — Evaluation runner.
- `evals/report.md` — Generated pass-rate report.

## Limitations

These results are from the local OfflineLLM, not a live Groq model evaluation. Live model behavior may differ.

## Conclusion

The 21 scripted evaluation conversations passed successfully. The tests cover the main restaurant assistant workflows, including lookup, menu search, availability, order calculations, and approval-required actions.