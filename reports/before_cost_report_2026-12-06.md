# Cost and latency report, 2026-12-06

Model: `gpt-6-luna`. Prices from `.env`: input $0.1 and output $0.5 per million tokens.
Each game: one warm-up run (not counted), then the fixed scenario below. Token counts are read from the model's own replies. Latency is measured inside the game service (gateway and network excluded).

## Midnight Mansion

Scenario: 3 interrogations, 1 room search, 1 file search, 1 accusation. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 5.0, maximum 5 |
| Latency per call | average 1.736 s, p50 1.178 s, p95 4.38 s |
| Latency per whole game | average 8.915 s, p95 10.979 s |
| Tokens per game | input 1206.0, output 568.5 (average) |
| Cost per game | average $0.0004, most expensive run $0.0005 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_game | 20 | 0.02 s | 0.031 s |
| interrogate | 60 | 1.165 s | 1.67 s |
| search_room | 20 | 4.098 s | 5.14 s |
| consult_files | 20 | 1.073 s | 1.547 s |
| accuse | 20 | 0.034 s | 0.282 s |
| confirm | 20 | 0.037 s | 0.085 s |

## Fridge Wars

Scenario: one standard list of five ingredients: rice, egg, carrot, spring onion, soy sauce. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 5.0, maximum 7 |
| Latency per call | average 3.733 s, p50 2.981 s, p95 6.294 s |
| Latency per whole game | average 18.92 s, p95 26.845 s |
| Tokens per game | input 3632.1, output 1154.3 (average) |
| Cost per game | average $0.0009, most expensive run $0.0014 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_order | 20 | 0.019 s | 0.034 s |
| cook_until_served | 20 | 19.329 s | 27.206 s |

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
| new_game_and_question | 20 | 0.226 s | 0.295 s |
| next_question | 80 | 0.229 s | 0.373 s |

## Whole arcade

| Game | Cost per game | Per 100 games | Per 1,000 games |
|---|---|---|---|
| Midnight Mansion | $0.0004 | $0.0405 | $0.4050 |
| Fridge Wars | $0.0009 | $0.0940 | $0.9400 |
| Quiz Showdown | $0.0000 | $0.0000 | $0.0000 |
| **Arcade (equal mix of the three)** | $0.0004 | **$0.0448** | **$0.4483** |

## Where the money goes

| Game | Step | Share of total cost |
|---|---|---|
| Fridge Wars | cook | 45.0% |
| Fridge Wars | judge | 20.6% |
| Midnight Mansion | search_room | 15.2% |
| Midnight Mansion | interrogate | 12.0% |
| Fridge Wars | inspect_pantry | 4.3% |
| Midnight Mansion | consult_files | 2.9% |

The most expensive step is **cook** in Fridge Wars, at 45.0% of all spend.

## One change, tested by re-running

This is the run before the change (`LLM_REASONING_EFFORT=medium`). The change and the before/after comparison are in the last section of `cost_report_2026-12-06.md`.
