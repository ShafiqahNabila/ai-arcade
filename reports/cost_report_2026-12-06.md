# Cost and latency report, 2026-12-06

Model: `gpt-6-luna`. Prices from `.env`: input $0.1 and output $0.5 per million tokens.
Each game: one warm-up run (not counted), then the fixed scenario below. Token counts are read from the model's own replies. Latency is measured inside the game service (gateway and network excluded).

## Midnight Mansion

Scenario: 3 interrogations, 1 room search, 1 file search, 1 accusation. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 5.0, maximum 5 |
| Latency per call | average 1.435 s, p50 1.211 s, p95 2.868 s |
| Latency per whole game | average 7.351 s, p95 8.352 s |
| Tokens per game | input 1206.0, output 346.3 (average) |
| Cost per game | average $0.0003, most expensive run $0.0004 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_game | 20 | 0.017 s | 0.025 s |
| interrogate | 60 | 1.055 s | 1.979 s |
| search_room | 20 | 2.67 s | 3.367 s |
| consult_files | 20 | 1.306 s | 1.663 s |
| accuse | 20 | 0.028 s | 0.043 s |
| confirm | 20 | 0.029 s | 0.062 s |

## Fridge Wars

Scenario: one standard list of five ingredients: rice, egg, carrot, spring onion, soy sauce. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 4.9, maximum 7 |
| Latency per call | average 3.234 s, p50 2.369 s, p95 5.808 s |
| Latency per whole game | average 15.863 s, p95 19.338 s |
| Tokens per game | input 272152.6, output 64386.6 (average) |
| Cost per game | average $0.0594, most expensive run $0.1082 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_order | 20 | 0.012 s | 0.028 s |
| cook_until_served | 20 | 16.352 s | 19.913 s |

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
| new_game_and_question | 20 | 0.19 s | 0.216 s |
| next_question | 80 | 0.189 s | 0.221 s |

## Whole arcade

| Game | Cost per game | Per 100 games | Per 1,000 games |
|---|---|---|---|
| Midnight Mansion | $0.0003 | $0.0294 | $0.2940 |
| Fridge Wars | $0.0594 | $5.94 | $59.41 |
| Quiz Showdown | $0.0000 | $0.0000 | $0.0000 |
| **Arcade (equal mix of the three)** | $0.0199 | **$1.99** | **$19.90** |

## Where the money goes

| Game | Step | Share of total cost |
|---|---|---|
| Fridge Wars | cook | 56.6% |
| Fridge Wars | judge | 28.7% |
| Fridge Wars | inspect_pantry | 14.2% |
| Midnight Mansion | interrogate | 0.2% |
| Midnight Mansion | search_room | 0.2% |
| Midnight Mansion | consult_files | 0.1% |

The most expensive step is **cook** in Fridge Wars, at 56.6% of all spend.

## One change, tested by re-running

Change: `LLM_REASONING_EFFORT` from `medium` to `low`. Everything else (model, prompts, scenarios, number of runs) stayed the same. Before: `reports/before_cost_report_2026-12-05.md`.

| Game | Cost per game before → after | Avg call latency before → after | Avg game time before → after |
|---|---|---|---|
| Midnight Mansion | $0.0004 → $0.0003 (-30.3%) | 1.73 s → 1.44 s (-17.0%) | 8.75 s → 7.35 s (-16.0%) |
| Fridge Wars | $0.0616 → $0.0594 (-3.6%) | 3.27 s → 3.23 s (-1.2%) | 15.08 s → 15.86 s (+5.2%) |
| Quiz Showdown | $0.0000 → $0.0000 (n/a) | 0.00 s → 0.00 s (n/a) | 0.00 s → 0.00 s (n/a) |

Arcade per 1,000 games: $20.68 → $19.90 (-3.8%).
