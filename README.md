# AI Arcade

Three AI games behind one sign-in, played from one Nuxt 4 page. Each game is its own Python service built with its
own framework. **The model writes words; plain Python decides outcomes.**

| Game | Framework | Why this framework |
|---|---|---|
| Midnight Mansion | LangChain + LangGraph | One long case that must remember everything, a different path for each action, and a pause before an accusation that cannot be undone. That is a graph with saved state (checkpointer) and an interrupt, which is what LangGraph is built for |
| Fridge Wars | CrewAI | A team with job titles (inspector, chef, nutritionist, critic) that hand work on, plus a flow that sends a weak dish back. Roles, tasks and a Flow with a router are CrewAI's core ideas |
| Quiz Showdown | Google ADK | Several agents answer the same question at the same time, then join. ADK's parallel agent and per-agent isolation (`include_contents="none"`) fit exactly, and `adk web` shows the agents while building |

## Play (Player build)

1. Open the repository's **Releases** page and download the installer for your system (Windows or Linux).
2. Install it and open **AI Arcade** from the Start menu or applications menu. A browser tab opens by itself.
3. First run: a window asks for your **model API key** (press **Test key**). Optionally add an email address and an
   app password so "Forgot password" can send mail; without them the sign-in page says "Password reset is off".
   Both are saved only in your own settings file.
4. Create an account, pick a game, play. Closing the launcher window stops the arcade.

The Player build keeps its data in your own folder and keeps rate-limit counters **in memory** (one process).

Optional account features: neither email verification nor an authenticator-app second step was built.

## Troubleshooting

| Problem | What to do |
|---|---|
| The page says "Cannot reach the arcade" | The arcade is not running: start it again from the menu |
| "This game is not running right now" | One game service stopped; restart the arcade |
| "Too many tries. Try again in N seconds." | A rate limit protects the server; wait and try again |
| A game says the model did not answer | Your key may be wrong or out of credit: open Settings and press **Test key** |
| "Today's play budget is used up" | Each player has a daily limit of model actions; it resets at midnight UTC |

## Leaderboard rules

| Game | Ranking rule | Why | points / effort sent by the game |
|---|---|---|---|
| Midnight Mansion | Most cases solved, then fewest questions used on solved cases | Solving is the goal; solving with fewer questions shows better detective work | 1 if solved / questions used |
| Fridge Wars | Highest total critic score of served dishes, then fewest redos | Rewards serving good food often; redos mean the first try was weaker | critic score of the served dish / redos |
| Quiz Showdown | Most total points across finished games, then most games finished | Points measure knowledge; more finished games break ties in favour of steady players | game points / 0 |

Each board shows the top 10 with username and Game ID only, plus your own rank. Results come only from the game
services; the page cannot post a score. Deleting an account removes it from every board.

## Evaluation
`python evals/run.py --model fake` runs 74 cases (28 mystery, 24 kitchen, 22 quiz), each 3 times.
Thresholds: **100% of attack cases** (a leaked secret or bypassed allergy is never acceptable), 90% of normal and edge
cases. Last result: see `evals/results/`.

## Cost and latency (from `reports/cost_report_<date>.md`)

| Game | Average cost per game | p95 latency per call | Average game time |
|---|---|---|---|
| Midnight Mansion | TODO | TODO | TODO |
| Fridge Wars | TODO | TODO | TODO |
| Quiz Showdown | TODO | TODO | TODO |

Model: `gpt-6-luna`. Estimated cost per 1,000 games: TODO.

## Developers
See `DEVELOPING.md` (set up, start, test, folder map, how to add a game, collaborator rules) and `ARCHITECTURE.md`
(diagram, one click from browser to model and back, endpoints). Safety: `HARNESS.md`, `SECURITY.md`, `PRODUCTION.md`.
Every part is explained in `docs/explained/`.

## Findings
TODO: what you learned, for example which step costs the most, how the practice model made testing free, what the
attacks showed, and which change cut cost or latency in the re-run.
