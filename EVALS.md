
# Evaluation Report — Day 15 (Version 2)

## Overview

The WhatsApp Restaurant Ordering Agent is evaluated using 21 scripted test conversations.

Day 15 adds Langfuse tracing to the evaluation runner to help monitor agent execution and investigate failures.

The evaluations use the local `OfflineLLM` and demo restaurant data for repeatable testing without consuming external LLM API requests.

## Test Coverage

The 21 test conversations cover:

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

## Langfuse Tracing

Langfuse tracing is integrated into the evaluation runner.

The tracing setup captures:

- LangGraph execution.
- Agent workflow activity.
- LLM generation activity when using a supported LLM.
- Evaluation case metadata.
- Evaluation session: `day15-evals-v2`.

Real LangGraph and Groq traces were also verified in the Langfuse dashboard.

## How to Run

Activate the virtual environment and run:

```powershell
$env:LLM_MODEL = " "
python evals/run_evals.py
```

A single space is used intentionally. The `.strip()` in `app/llm.py` converts it to an empty model setting and selects `OfflineLLM`.

## Evaluation Results — Version 2

| Metric | Result |
|---|---:|
| Total test conversations | 21 |
| Passed | 21 |
| Failed | 0 |
| Pass rate | 100% |
| Langfuse tracing | Enabled |

**Final result: 21/21 tests passed (100%).**

Detailed results are available in `evals/report.md`.

## Evaluation Files

- `evals/conversations.yaml` — 21 scripted test conversations.
- `evals/run_evals.py` — Evaluation runner with Langfuse tracing.
- `evals/report.md` — Generated Version 2 pass-rate report.
- `app/tracing.py` — Langfuse tracing configuration.

## Limitations

The 21/21 evaluation result was produced using the local OfflineLLM, not a live Groq model.

Live LLM responses may behave differently. Langfuse traces from the live Groq model were separately verified in the dashboard.

## Conclusion

Day 15 successfully added Langfuse tracing to the evaluation workflow.

All 21 scripted evaluation conversations passed, achieving a 100% pass rate. The tracing integration provides visibility into agent execution and helps investigate future evaluation failures.
