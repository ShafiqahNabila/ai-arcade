# Production readiness (brief section 9)

## 1. Evaluation in production

| Item | What we do | Why |
|---|---|---|
| Eval harness in CI on every change | TODO | TODO |
| Safety cases are release blockers | TODO | TODO |
| Re-run evals when the model version changes | TODO | TODO |
| Sample live games for review | TODO | TODO |
| Player feedback (optional) | TODO | TODO |

## 2. Latency and cost in production

| Item | What we do | Why |
|---|---|---|
| Record latency, tokens and cost per model call | TODO | TODO |
| Dashboard (p50/p95, cost per game, error rate, per game and model) | TODO | TODO |
| Budgets (per game, per player per day, per month) | TODO | TODO |
| Alerts (p95 over target, error rate, daily cost) | TODO | TODO |
| Timeouts and capped retries | TODO | TODO |
| Re-run the 20-game report after changes | TODO | TODO |

## 3. What we monitor

TODO

## 4. What raises an alert

| Alert | Threshold | Who hears it |
|---|---|---|
| TODO | TODO | TODO |

## 5. What we log

| Field | Example |
|---|---|
| Time, service, level | TODO |
| Request ID | TODO |
| Player ID (Game ID, never email) | TODO |
| Game and game ID | TODO |
| Step and event | TODO |
| Model, tokens, latency, cost | TODO |
| Outcome | TODO |

## 6. What we never log

TODO (passwords, session tokens, API keys, the secret answer, full prompts for ordinary traffic ...)

## 7. Traces, rotation and retention

TODO (trace tool, retention, who has access, log rotation schedule)
