# The cost and latency report explained (brief section 7)

## Files

| File | What it does |
|---|---|
| `report.py` | The command (standard Python only, so it runs from any Python). Shows the expected number of model calls, asks "Continue? (y/n)", starts one runner per game in that game's own `.venv`, then writes the three report files |
| `report_runner.py` | Plays the fixed scenario inside one game's environment, against the service's real routes, and returns every model call the service recorded (`shared/recorder.py`) and the time of every player action |
| `reports/cost_report_<date>.csv` | One row per model call: `game,run,step,started_at,ended_at,latency_s,input_tokens,output_tokens,cost_usd,outcome,retries,model`. Runs 1 to 20; the warm-up (run 0) is not in the file |
| `reports/summary.json` | For each game `runs, calls_avg, latency_call_avg/p50/p95, latency_game_avg/p95, tokens_in_avg, tokens_out_avg, cost_game_avg, cost_game_max, error_rate` (plus `calls_max` and `retry_rate`); at the top `price_input_per_m, price_output_per_m, model, date` |
| `reports/cost_report_<date>.md` | The readable report: one table per game, the latency per player action, the whole arcade, cost per 100 and per 1,000 games, the most expensive step, and a section for your tested change |

## How the numbers are made (so you can explain them)
- **Token counts** come from the model's own reply (`usage_metadata` in LangChain, `token_usage` in CrewAI,
  `usage_metadata` events in ADK), never from a guess.
- **Cost per call** = input tokens × input price / 1,000,000 + output tokens × output price / 1,000,000. Prices come
  from `.env`, so a price change needs no code change.
- **Latency per call** = end time minus start time of that call. **Latency per game** = last call's end minus first
  call's start in that run. **Latency per action** = from sending the action to the game service until its reply (for
  Fridge Wars: from "Cook" until the job is finished): this is what the player feels.
- **p50 / p95**: linear interpolation between the closest ranks (the same rule as numpy's default), so the checker
  gets the same numbers when it recomputes them from the CSV.
- **Error rate** = calls whose outcome is not `ok`, divided by all calls.
- **Spending limit**: `REPORT_LIMIT_USD` in `.env` (default 2.00). The runner stops a game as soon as the limit is
  passed, and the report says so.
- What counts as one "model call": Midnight Mansion and Quiz Showdown record every single model request. Fridge Wars
  records one call per CrewAI crew run (the inspector, the chef plus nutritionist together, the critic), because CrewAI
  reports tokens per crew run. Say this in your report.

## Settings in `.env` for OpenAI
```
LLM_PROVIDER=openai
LLM_MODEL=gpt-4o-mini
LLM_API_KEY=sk-...your key...
PRICE_INPUT_PER_M=0.15
PRICE_OUTPUT_PER_M=0.60
REPORT_LIMIT_USD=2
```
Check the two prices on OpenAI's own pricing page on the day you run the report, and write that date in the report.
