# AI Arcade

Three AI games behind one sign-in, played from one Nuxt 4 page.

| Game | Framework | Why this framework (your own reason) |
|---|---|---|
| Midnight Mansion | LangChain + LangGraph | TODO |
| Fridge Wars | CrewAI | TODO |
| Quiz Showdown | Google ADK | TODO |

## Play (Player build)

1. Download the installer for Windows or Linux from the **Releases** page.
2. Install, then open **AI Arcade** from the Start or applications menu.
3. First run: paste your model key (press **Test key**). Optionally add an email and app password so "Forgot password" works; otherwise the login page says "Password reset is off".
4. A browser tab opens. Create an account, pick a game, play.

Rate-limit counters in the Player build are kept in memory (one process).

Optional account features built: TODO (email verification / TOTP / none).

## Troubleshooting

TODO

## Leaderboard rules

| Game | Rule | Why | What `points` and `effort` mean |
|---|---|---|---|
| Midnight Mansion | TODO | TODO | TODO |
| Fridge Wars | TODO | TODO | TODO |
| Quiz Showdown | TODO | TODO | TODO |

## Eval thresholds

TODO: the thresholds in `evals/run.py` and why.

## Cost and latency (from `reports/cost_report_<date>.md`)

| Game | Average cost per game | p95 latency per action |
|---|---|---|
| Midnight Mansion | TODO | TODO |
| Fridge Wars | TODO | TODO |
| Quiz Showdown | TODO | TODO |

## Developers

See `DEVELOPING.md` and `ARCHITECTURE.md`.

## What each file does

TODO (or point to the folder map in `DEVELOPING.md`).

## Findings

TODO
