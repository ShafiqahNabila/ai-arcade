# Developing AI Arcade

## Needs

Python 3.11+, Node.js (current LTS), Docker, Git.

## Set up (once)

```bash
git clone <your repo url> ai-arcade && cd ai-arcade
cp .env.example .env          # fill it in; LLM_PROVIDER=fake needs no key
./scripts/setup.sh            # Windows: scripts\setup.ps1
```

Setup makes **one virtual environment per service** (`gateway/.venv`, `mystery/.venv`, `kitchen/.venv`, `quiz/.venv`) so LangGraph, CrewAI and ADK never fight over versions, then starts PostgreSQL, Redis and Mailpit in Docker.

## Start and stop

```bash
./scripts/start.sh            # Windows: scripts\start.ps1
# page http://localhost:3100  mail http://localhost:8025
./scripts/stop.sh
```

Or everything in containers: `docker compose up --build` (practice model when `LLM_PROVIDER=fake`).

## Test

```bash
cd mystery && PYTHONPATH=../shared:../harness .venv/bin/pytest -q    # same for each service
python evals/run.py --model fake
```

## Folder map

| Folder / file | What it is |
|---|---|
| `shared/` | Settings, practice model, call recorder, structured logs. On every service's `PYTHONPATH` |
| `gateway/` | FastAPI: accounts, JWT, rate limits, forwarding, results, leaderboards |
| `mystery/` | Midnight Mansion, LangChain + LangGraph |
| `kitchen/` | Fridge Wars, CrewAI |
| `quiz/` | Quiz Showdown, Google ADK (`adk web` from inside `quiz/` shows `quiz_agents`) |
| `harness/` | Input cleaning, output validation, budgets, `never_in` test helper |
| `web/` | Nuxt 4 app (`app/` pages, `server/api/` proxy to the gateway) |
| `evals/` | Case files, graders, `run.py` gate, `results/` |
| `report.py`, `reports/` | Cost and latency report |
| `packaging/` | Player build launcher and installer notes |
| `scripts/` | Setup, start, stop |

## How to add a game

TODO: new service folder with its own `requirements.txt` and `.venv`, a port, an entry in `gateway/proxy.py` (`SERVICES`, `ALLOWED_PATHS`), `results.GAMES` and `RANKING`, a Nuxt page and composable, eval cases, a row in `arcade.json`.

## Rules for collaborators

- Fork and open a pull request, or ask to be added as a collaborator.
- Work on a branch. Never push straight to `main`.
- Run the tests and `python evals/run.py --model fake` before each pull request.
- Never commit `.env`. If a key leaks, revoke it at the provider; deleting the commit is not enough.
