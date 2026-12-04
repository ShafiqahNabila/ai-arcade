# Production readiness (brief section 9)

What we would add or switch on before real players arrive. Items marked **built** already exist in this repository.

## 1. Evaluation in production

| Item | What we do | Why |
|---|---|---|
| Run the eval harness in CI on every change | `.github/workflows/ci.yml` runs every service's tests, then `python evals/run.py --model fake` on each pull request; a red build cannot be merged | A prompt or model change must not break a rule silently |
| Safety cases are release blockers | The gate's threshold for `attack` cases is 100% (`evals/run.py` `THRESHOLDS`, **built**). Any leaked secret or bypassed allergy check fails the build | One leaked killer or one missed allergy is a real harm, not a percentage |
| Re-run evals when the model version changes | `LLM_MODEL` is pinned to a dated model name in production; changing it requires `python evals/run.py --model real` and a new cost report in the same pull request | Providers update models and behaviour shifts |
| Sample live games for review | Each week, 20 random finished games per game are pulled from the traces and read by a developer; every bad one becomes a new case in `evals/cases/<game>.json` | Real players find cases we never thought of |
| Player feedback (optional) | A thumbs up or down under each finished game, saved with the game's request ID so it can be joined to its trace | Cheap signal of where quality drops |

## 2. Latency and cost in production

| Item | What we do | Why |
|---|---|---|
| Record latency, tokens and cost for every model call | `shared/logs.timed_model_call` writes one log line per call with game, step, model, input and output tokens, latency and cost (**built**); a log shipper sends them to the metrics store | The same fields as the cost report, now for real traffic |
| Dashboard | Grafana (or similar) with p50 and p95 latency per call and per player action, cost per game, error rate, per game and per model | Shows trends, not one average |
| Budgets | Per player per day: 300 model actions (`DAILY_MODEL_ACTIONS`, **built**); per game: 30 model steps and 40,000 tokens (`guard.within_budget`, **built**); per month: a hard limit set on the OpenAI account | A stuck loop or an attacker cannot run up the bill |
| Alerts | p95 action latency over 15 s for 10 minutes; model error rate over 5% for 5 minutes; daily cost over 150% of the 7-day average; 429 rate per player suddenly high | We hear about it before the invoice or the complaints |
| Timeouts and retries with a cap | 30 s per model call with 1 retry (**built**, `guard.MODEL_TIMEOUT_SECONDS`), 60 s gateway timeout, CrewAI `max_iter=3` | A slow model must not hang the page |
| Re-run the 20-game report after every model or prompt change | `python report.py --runs 20 --yes` in the same pull request as the change | Keeps the cost estimate honest |

## 3. What we monitor
Requests per minute and status codes per service; p50 and p95 latency per endpoint and per player action; model calls,
tokens and cost per game and per model; model error and retry rate; rate-limit hits (429) per rule; sign-in failures
per IP; rejected inputs and failed safety checks per game; log lines per level per service; CPU, memory and disk of each
container; database connections and Redis memory.

## 4. What raises an alert

| Alert | Threshold | Who hears it |
|---|---|---|
| Slow game | p95 player-action latency over 15 s for 10 minutes | On-call developer |
| Model errors | Error rate over 5% of model calls for 5 minutes | On-call developer |
| Spend | Daily cost over 150% of the 7-day average, or over the monthly budget pace | Project owner |
| Attack pattern | More than 50 `input_rejected` or failed safety checks per hour, or one IP with over 100 sign-in failures per hour | On-call developer |
| Error log jump | ERROR lines per minute more than 3 times the usual level | On-call developer |
| Service down | `/api/health` reports a game as false for 2 minutes | On-call developer |

## 5. What we log (one JSON object per line, **built** in `shared/logs.py`)

| Field | Example |
|---|---|
| Time, service, level | `2026-12-03T10:15:02Z`, `kitchen`, `INFO` |
| Request ID (made by the gateway, passed to every service) | `req_8f2a1c...` |
| Player ID (the Game ID, never the email) | `TQ-AB12CD34` |
| Game and game ID | `quiz`, `3f9c...` |
| Step and event | `contestant_answer`, `input_rejected`, `order_failed`, `login_failed` |
| Model, input tokens, output tokens, latency ms, cost | `gpt-6-luna, 412, 96, 1830, 0.0001` |
| Outcome | `ok`, `error`, `rejected` |

The gateway also logs one line per request (method, path, status, latency), never the query string.

## 6. What we never log
Passwords, password hashes, session and refresh tokens, reset tokens, the internal secret, API keys, emails, the
mystery solution, the quiz answer key before the round ends, and full prompts or replies for ordinary traffic.
`logs.clean_fields` replaces any field whose name contains `password`, `token`, `secret`, `key`, `cookie`, `email`,
`prompt` or `hash` with `[hidden]` (**built**), and cuts long values at 300 characters.

## 7. Traces, rotation and retention
- Full prompts and replies go only to a trace tool (self-hosted Langfuse or Arize Phoenix), kept 14 days, readable only
  by developers with their own accounts.
- Log files rotate at midnight and the last 7 days are kept (`LOG_DIR` and `KEEP_DAYS` in `shared/logs.py`, **built**);
  central log storage keeps 30 days.
- Results and accounts stay in the database; deleting an account deletes its results at once (**built**).
