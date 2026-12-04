# Developing AI Arcade

## What you need
Python 3.11 or 3.12, Node.js (current LTS, 20 or newer), Git, and Docker Desktop for the full Developer build.

## Set up (once)

Windows (Command Prompt, in the repository folder):
```cmd
copy .env.example .env
scripts\setup_venvs.bat
scripts\setup_web.bat
```
Linux or macOS:
```bash
cp .env.example .env
./scripts/setup.sh
```
The setup makes **one virtual environment per service** (`gateway/.venv`, `mystery/.venv`, `kitchen/.venv`,
`quiz/.venv`) so LangGraph, CrewAI and ADK never fight over versions, then installs the web app.

Fill in `.env`. For local work without Docker:
```
LLM_PROVIDER=fake
LLM_MODEL=fake
DATABASE_URL=sqlite:///./arcade.db
REDIS_URL=
JWT_SECRET=<python -c "import secrets; print(secrets.token_urlsafe(48))">
INTERNAL_SECRET=<another one>
COOKIE_SECURE=false
LOG_LEVEL=INFO
```
For a real model: `LLM_PROVIDER=openai`, `LLM_MODEL=gpt-6-luna`, `LLM_API_KEY=sk-...`, `LLM_SEND_TEMPERATURE=false`,
`LLM_REASONING_EFFORT=low`, `PRICE_INPUT_PER_M`, `PRICE_OUTPUT_PER_M`.

## Start and stop

Local (five windows: three games, gateway, web):
```cmd
scripts\start_all.bat
```
Open http://localhost:3100. Close the windows to stop. Health: http://127.0.0.1:8300/api/health.

Developer build with Docker (PostgreSQL, Redis and Mailpit as in the brief):
```cmd
docker compose up --build
```
Page on http://localhost:3100, test mailbox on http://localhost:8025. `docker compose down` stops it
(`docker compose down -v` also deletes the database). With `LLM_PROVIDER=fake` in `.env` it uses the practice model.

HTTPS demo: install Caddy 2.11.9 or newer, start the arcade, then `caddy run` in the repository folder and open
https://arcade.localhost (see `SECURITY.md`).

## Test

```cmd
scripts\test_all.bat                     unit tests of every service (practice model, no key)
python evals\run.py --model fake         the eval gate: exit code 0 only if every game passes
python report.py --model fake --runs 3 --yes     free dry run of the cost report
python report.py                         the real report (asks before spending)
cd web && npm audit                      and pip-audit -r <service>/requirements.txt, before hand-in
```

## Folder map

| Folder or file | What it is |
|---|---|
| `shared/` | Settings (`arcade.py`), practice model, call recorder, structured logs. On every service's `PYTHONPATH` |
| `harness/` | Input cleaning, output validation, budgets, `never_in` (used by all games) |
| `gateway/` | FastAPI: accounts, JWT, rate limits, forwarding, results, leaderboards (`tests/` has 71 tests) |
| `mystery/` | Midnight Mansion, LangChain + LangGraph (`data/` holds the case; only `case.judge` reads `solution.json`) |
| `kitchen/` | Fridge Wars, CrewAI (`rules.py` holds every rule the model must not decide) |
| `quiz/` | Quiz Showdown, Google ADK (`adk web` from inside `quiz/` shows `quiz_agents`) |
| `web/` | Nuxt 4 app: `app/` pages, composables, middleware; `server/api/` the only door to the gateway |
| `evals/` | Case files, graders, per-game runner, `run.py` gate, `results/` (committed) |
| `report.py`, `report_runner.py`, `reports/` | Cost and latency report (final files committed with `git add -f`) |
| `packaging/` | Player build: launcher and installer notes |
| `scripts/` | Setup, start, test |
| `docs/explained/` | One explanation per part, for anyone reading the code |
| `docker-compose.yml`, `*/Dockerfile` | The Developer build |
| `Caddyfile` | HTTPS reverse proxy for the transport test |

## How to add a game
1. New folder `<game>/` with its own `requirements.txt` (start with `-r ../shared/requirements.txt`), `.venv`,
   `main.py` (every route behind `from_gateway`), `rules.py` for everything code must decide, and `tests/`.
2. Pick a port (next free: 8304). Add it to `scripts/start_all.bat`, `docker-compose.yml` and `arcade.json`.
3. Gateway: add the service to `proxy.SERVICES`, its paths to `proxy.ALLOWED_PATHS` and `NEW_GAME_PATH`, the game to
   `results.GAMES`, `RANKING`, `COLUMNS` and a sort rule in `results._sort_key`.
4. When a game ends, return `{"finished": {"ref", "outcome", "points", "effort"}}` in the reply.
5. Web: a composable `use<Game>.ts`, a page `pages/games/<game>/index.vue`, an entry in `GAMES` in
   `useLeaderboard.ts`, and the game name in the allow-list of `server/api/[...path].ts`.
6. Add at least 20 eval cases in `evals/cases/<game>.json` and a runner class in `evals/game_runner.py`.

## Rules for collaborators
- Join by forking and opening a pull request, or ask to be added as a collaborator.
- Work on a branch (`git switch -c feature/<name>`). Never push straight to `main`.
- Before each pull request: `scripts\test_all.bat` and `python evals\run.py --model fake` must pass.
- Never commit `.env`, keys, `*.db`, `.venv`, `node_modules` or logs. If a key ever reaches GitHub, revoke it at the
  provider at once: deleting the commit does not make it safe.
- Keep the rule of the project: the model writes words; plain Python decides outcomes.
