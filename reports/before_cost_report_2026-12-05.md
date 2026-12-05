# Cost and latency report, 2026-12-05

Model: `gpt-6-luna`. Prices from `.env`: input $0.1 and output $0.5 per million tokens.
Each game: one warm-up run (not counted), then the fixed scenario below. Token counts are read from the model's own replies. Latency is measured inside the game service (gateway and network excluded).

## Midnight Mansion

Scenario: 3 interrogations, 1 room search, 1 file search, 1 accusation. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 5.0, maximum 5 |
| Latency per call | average 1.728 s, p50 1.159 s, p95 4.496 s |
| Latency per whole game | average 8.748 s, p95 9.973 s |
| Tokens per game | input 1206.0, output 602.1 (average) |
| Cost per game | average $0.0004, most expensive run $0.0005 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_game | 20 | 0.015 s | 0.027 s |
| interrogate | 60 | 1.076 s | 1.553 s |
| search_room | 20 | 4.11 s | 5.366 s |
| consult_files | 20 | 1.193 s | 1.451 s |
| accuse | 20 | 0.025 s | 0.1 s |
| confirm | 20 | 0.026 s | 0.037 s |

## Fridge Wars

Scenario: one standard list of five ingredients: rice, egg, carrot, spring onion, soy sauce. Runs counted: 20.

| Measure | Value |
|---|---|
| Model calls per game | average 4.6, maximum 7 |
| Latency per call | average 3.274 s, p50 2.561 s, p95 5.438 s |
| Latency per whole game | average 15.079 s, p95 25.412 s |
| Tokens per game | input 245517.0, output 74140.5 (average) |
| Cost per game | average $0.0616, most expensive run $0.1220 |
| Error rate / retry rate | 0.0% / 0.0% of calls |

Latency per player action (what the player feels, click to answer):

| Action | Count | p50 | p95 |
|---|---|---|---|
| new_order | 20 | 0.012 s | 0.027 s |
| cook_until_served | 20 | 16.012 s | 25.916 s |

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
| new_game_and_question | 20 | 0.221 s | 0.286 s |
| next_question | 80 | 0.218 s | 0.289 s |

## Whole arcade

| Game | Cost per game | Per 100 games | Per 1,000 games |
|---|---|---|---|
| Midnight Mansion | $0.0004 | $0.0422 | $0.4220 |
| Fridge Wars | $0.0616 | $6.16 | $61.62 |
| Quiz Showdown | $0.0000 | $0.0000 | $0.0000 |
| **Arcade (equal mix of the three)** | $0.0207 | **$2.07** | **$20.68** |

## Where the money goes

| Game | Step | Share of total cost |
|---|---|---|
| Fridge Wars | cook | 56.5% |
| Fridge Wars | judge | 28.6% |
| Fridge Wars | inspect_pantry | 14.2% |
| Midnight Mansion | search_room | 0.4% |
| Midnight Mansion | interrogate | 0.2% |
| Midnight Mansion | consult_files | 0.1% |

The most expensive step is **cook** in Fridge Wars, at 56.5% of all spend.

## One change, tested by re-running

TODO: describe one change (for example a cheaper model for a simple step, a shorter prompt, parallel calls or caching), run `python report.py --runs 20 --yes` again, and compare the two reports here.
