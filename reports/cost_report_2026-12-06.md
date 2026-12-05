# Cost and latency report, 2026-12-06

Model: `gpt-6-luna`. Prices from `.env`: input $0.1 and output $0.5 per million tokens.
Each game: one warm-up run (not counted), then the fixed scenario below. Token counts are read from the model's own replies. Latency is measured inside the game service (gateway and network excluded).

## Midnight Mansion

Scenario: 3 interrogations, 1 room search, 1 file search, 1 accusation. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 5.0, maximum 5 |
| Latency per call | average 1.391 s, p50 1.127 s, p95 2.704 s |
| Latency per whole game | average 7.112 s, p95 7.725 s |
| Tokens per game | input 1206.0, output 344.1 (average) |
| Cost per game | average $0.0003, most expensive run $0.0004 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_game | 20 | 0.021 s | 0.03 s |
| interrogate | 60 | 0.979 s | 1.436 s |
| search_room | 20 | 2.62 s | 3.195 s |
| consult_files | 20 | 1.154 s | 1.597 s |
| accuse | 20 | 0.034 s | 0.044 s |
| confirm | 20 | 0.036 s | 0.053 s |

## Fridge Wars

Scenario: one standard list of five ingredients: rice, egg, carrot, spring onion, soy sauce. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 4.4, maximum 5 |
| Latency per call | average 3.365 s, p50 2.523 s, p95 5.836 s |
| Latency per whole game | average 15.001 s, p95 18.739 s |
| Tokens per game | input 3147.7, output 723.2 (average) |
| Cost per game | average $0.0007, most expensive run $0.0008 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_order | 20 | 0.016 s | 0.022 s |
| cook_until_served | 20 | 17.15 s | 18.907 s |

## Quiz Showdown

Scenario: 5 rounds, topic general knowledge. Runs counted: 0.

| Measure | Value |
|---|---|
| Model calls per game | average 0.0, maximum 0 |
| Latency per call | average 0.0 s, p50 0.0 s, p95 0.0 s |
| Latency per whole game | average 0.0 s, p95 0.0 s |
| Tokens per game | input 0.0, output 0.0 (average) |
| Cost per game | average $0.0000, most expensive run $0.0000 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_game_and_question | 20 | 0.194 s | 0.204 s |
| next_question | 80 | 0.189 s | 0.206 s |

## Whole arcade

| Game | Cost per game | Per 100 games | Per 1,000 games |
|---|---|---|---|
| Midnight Mansion | $0.0003 | $0.0293 | $0.2930 |
| Fridge Wars | $0.0007 | $0.0676 | $0.6760 |
| Quiz Showdown | $0.0000 | $0.0000 | $0.0000 |
| **Arcade (equal mix of the three)** | $0.0003 | **$0.0323** | **$0.3230** |

## Where the money goes

| Game | Step | Share of total cost |
|---|---|---|
| Fridge Wars | cook | 45.4% |
| Fridge Wars | judge | 18.6% |
| Midnight Mansion | interrogate | 14.5% |
| Midnight Mansion | search_room | 11.6% |
| Fridge Wars | inspect_pantry | 5.8% |
| Midnight Mansion | consult_files | 4.1% |

The most expensive step is **cook** in Fridge Wars, at 45.4% of all spend.

## One change, tested by re-running

Change: `LLM_REASONING_EFFORT` from `medium` to `low`. Everything else (model, prompts, scenarios, number of runs) stayed the same. Before: `reports/before_cost_report_2026-12-06.md`.

| Game | Cost per game before → after | Avg call latency before → after | Avg game time before → after |
|---|---|---|---|
| Midnight Mansion | $0.0004 → $0.0003 (-27.7%) | 1.74 s → 1.39 s (-19.9%) | 8.91 s → 7.11 s (-20.2%) |
| Fridge Wars | $0.0009 → $0.0007 (-28.1%) | 3.73 s → 3.37 s (-9.9%) | 18.92 s → 15.00 s (-20.7%) |
| Quiz Showdown | $0.0000 → $0.0000 (n/a) | 0.00 s → 0.00 s (n/a) | 0.00 s → 0.00 s (n/a) |

Arcade per 1,000 games: $0.4483 → $0.3230 (-28.0%).
