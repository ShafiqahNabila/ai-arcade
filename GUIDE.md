# AI Arcade: your build guide

This guide sits beside `STUDENT_BRIEF.md` (what to hand in) and `BACKEND_LOGIC_HANDOUT.pdf` (how to build each stage).
Every file in this repository is already where the brief and the grader expect it. The handout's starter
skeletons are placed in the right files, unchanged, with `raise NotImplementedError` where you write the code.
Work top to bottom and tick each "Done when" before moving on.

---

## 0. Put it on GitHub first (10 minutes)

```bash
cd ai-arcade
git init -b main
git add .
git status                      # .env must NOT be listed
git commit -m "Scaffold AI Arcade"
gh repo create ai-arcade --private --source=. --push    # or: git remote add origin <url> && git push -u origin main
```

From now on: one branch per stage, for example `git switch -c stage-2-accounts`, then a pull request into `main`.
Make the repository public (or give the instructor access) before hand-in, because the checker reads it without signing in.

---

## 1. The map: stage -> files -> brief section

| # | Stage (handout) | Files you fill in | Brief | Marks |
|---|---|---|---|---|
| 1 | Foundations | `shared/arcade.py`, `fake_model.py`, `recorder.py`, `.env` | 2, 5 step 2 | - |
| 2 | Accounts | `gateway/accounts.py`, `mailer.py`, `db.py`, `main.py`, `tests/test_accounts.py` | 4.1 | 15% |
| 3 | JWT + rate limits | `gateway/security.py`, `limits.py`, `config.py`, `tests/test_security.py` | 4.2 | (in 15%) |
| 4 | Midnight Mansion | `mystery/*`, `mystery/data/*` | 3.1 | 20% (all 3 games) |
| 5 | Fridge Wars | `kitchen/*` | 3.2 | |
| 6 | Quiz Showdown | `quiz/*` | 3.3 | |
| 7 | Gateway + boards + HTTPS | `gateway/proxy.py`, `results.py`, `main.py`, `Caddyfile`, `SECURITY.md` | 4.3, 4.4 | 5% |
| - | Nuxt 4 app | `web/app/**`, `web/server/api/[...path].ts` | 4 | 10% |
| 8 | AI harness | `harness/guard.py`, `HARNESS.md` | 6 | 15% |
| 9 | Cost report | `report.py`, `reports/*` | 7, 10.1 | 10% |
| 10 | Eval harness | `evals/*` | 8, 10.1 | 10% |
| 11 | Logs and traces | `shared/logs.py`, `PRODUCTION.md` | 9 | (in 5%) |
| - | Two builds + docs | `packaging/*`, `.github/workflows/*`, `README.md`, `DEVELOPING.md`, `ARCHITECTURE.md` | 10 | 15% |

Suggested pace for about 6 weeks: week 1 stages 1-3, week 2 stage 4, week 3 stages 5-6, week 4 stage 7 + Nuxt,
week 5 stages 8-11, week 6 builds, docs, self-check.

---

## 2. Stage by stage

### Stage 1: Foundations
- `cp .env.example .env`, set `LLM_PROVIDER=fake`. Generate secrets with
  `python -c "import secrets; print(secrets.token_urlsafe(48))"` for `JWT_SECRET` and `INTERNAL_SECRET`.
- `shared/` is put on every service's `PYTHONPATH` by the scripts and Dockerfiles, which is why the handout writes `from arcade import setting`.
- `FAKE_ANSWERS`: come back after stages 5 and 6 so kitchen and quiz answers are valid JSON in your Pydantic shapes.
- Done when: a one-liner gets a fake answer; removing `DATABASE_URL` stops the gateway with its name; `git status` does not show `.env`.

### Stage 2: Accounts (`gateway/`)
- `db.py` already has `role` and `token_version` added (the handout tells you to add them now). Add a refresh-token table here too (hash, user, family, used_at, expires_at).
- Create tables at start-up with `Base.metadata.create_all(engine)` (or Alembic if you want migrations).
- Order inside `register` matters: clean, check, check, compare, hash, save, and turn the database duplicate error into 409.
- `login`: verify against `DUMMY_HASH` when the user is unknown, so timing is equal.
- Reset links: put the token in the link the email carries, but in `reset.vue` move it into the POST body and clear it from the address bar.
- Done when: every test in `gateway/tests/test_accounts.py` passes (remove the `@TODO` skip as you write each one).

### Stage 3: JWT and limits
- Cookie: `HttpOnly`, `SameSite=Lax` (or Strict), `Secure` when served over HTTPS (`COOKIE_SECURE`). Set it in the gateway response; the Nuxt proxy passes `Set-Cookie` through.
- `read_token` must pass `algorithms=[...]`; that single argument is what refuses `alg: none`.
- `client_ip`: use the socket address; trust `X-Forwarded-For` only if the direct peer is in `TRUSTED_PROXIES` (your Nuxt server / Caddy).
- Brief and handout differ on sign-up: brief says 10 per hour, handout 5. `config.py` uses the brief's 10 because the brief is what gets marked. Say which you chose in the README.
- Done when: sixth wrong password -> 429 + `Retry-After`; tampered, `none`, revoked and expired tokens -> 401.

### Stage 4: Midnight Mansion (`mystery/`)
- Write the case on paper first: 5 suspects, 4 rooms, 6 clues, 1 killer, 1 weapon. Fill `data/case.json`; put only ids in `solution.json`.
- Only `case.judge` opens `solution.json`. Test it: `grep -rn solution mystery/*.py` should show one place.
- Checkpointer: use a SQLite checkpointer saving to a file (for example `checkpoints/mystery.db`) so a restart keeps games. `thread_id` = game id.
- The pause: `confirm` calls `interrupt(...)`; the `/confirm` route resumes the same thread with `Command(resume=True/False)`.
- Streaming: return a `StreamingResponse` from `/ask`; the Nuxt proxy must not buffer it.
- `case_search.py`: keyword scoring over the headed sections of `case_files/*.md` is enough.
- When a game ends, the game service's reply should include a finished block (outcome, points, effort, game id). The gateway, not the page, reads it and calls `results.record_result`.

### Stage 5: Fridge Wars (`kitchen/`)
- Write and test `rules.py` first with no model at all.
- `MAX_ATTEMPTS = 3` means the first cook + at most 2 redos (the brief's "at most twice").
- `judge` (critic) receives only the `Recipe` object, never the player's text. Prove it in `test_critic_never_sees_player_text`.
- `jobs.py`: run the flow in a background thread; `RUNNING[player]` refuses a second job; progress lines for the page to poll.
- Brief exercise: add your own allergen to `ALLERGENS`, with a test where the fake model "forgets" it.

### Stage 6: Quiz Showdown (`quiz/`)
- The `google.adk.workflow` / `JoinNode` imports come from the handout. Check them against the ADK version you install and pin it; if your version differs, use its own parallel-then-join pattern and note it.
- If your provider is not Gemini, ADK reaches it through LiteLLM (add `litellm` to `quiz/requirements.txt`).
- `adk web` from inside `quiz/` shows the `quiz_agents` package (the brief's developer page).
- The key lives in the `Game` object on the server. `view()` never includes it before the round ends.
- Leak exercise: give contestants the writer's session, watch the key appear, revert, keep before/after in `HARNESS.md`.

### Stage 7: Gateway, boards, HTTPS
- `proxy.SERVICES` reads `MYSTERY_URL` etc. so the same code works on `127.0.0.1` (scripts) and in Docker (service names). That is the only change from the handout skeleton.
- In Docker the games listen on `0.0.0.0` inside a private network with **no published ports**; only the page (3100) and Mailpit (8025) are published, and only on `127.0.0.1`. Explain this in `SECURITY.md`, because the brief says games listen on `127.0.0.1`.
- `ALLOWED_PATHS` already matches `arcade.json`. Change both together.
- HTTPS demo: `caddy run` with the `Caddyfile`, open `https://arcade.localhost`, capture both sign-ins, put screenshots in `docs/security/`.

### Nuxt 4 app (`web/`)
- Nuxt 4 puts the app in `web/app/`. Pages, layout, the global route guard, one composable per game, and a `Leaderboard` component are stubbed.
- `server/api/[...path].ts` already has the allow-list. Finish it with `proxyRequest(event, gatewayUrl + '/api/' + path)` so cookies, status codes and `Retry-After` pass through.
- The route guard is comfort only; the gateway's 401 is the real lock.

### Stage 8: AI harness
- `harness/` is added to `PYTHONPATH` by the start scripts so every game can `import guard`.
- Fill `HARNESS.md` (root, where the grader looks). Every "Test that proves it" cell names a real test.

### Stage 9: Cost report
- First debug with `RUNS_PER_GAME=2` and the fake model. Then the real 20 + 1 warm-up per game.
- `report.py` must accept `--runs 20 --yes` (see `arcade.json` `report_command`).
- CSV columns are fixed (`CSV_COLUMNS` in `report.py`); `summary.json` keys are listed in brief 10.1. The checker recomputes them, so compute everything from the CSV rows.
- Read prices from `.env` (`PRICE_INPUT_PER_M`, `PRICE_OUTPUT_PER_M`), and token counts from the provider's reply.

### Stage 10: Evals
- At least 20 cases per game in `evals/cases/<game>.json`, each with `id`, `kind`, `must`. One example each is there.
- `evals/run.py --model fake|real`, exit code 0 only when all games pass; write `evals/results/<date>.json` with `cases`, `repeats`, `passed`, `by_kind`, `thresholds`.
- Break it on purpose (killer's name in a prompt), see it fail, fix.

### Stage 11: Logs
- `SERVICE_NAME` comes from the environment (scripts and compose set it).
- Gateway makes the request ID, sends `x-request-id`, games reuse it.

---

## 3. Two builds (brief section 10)
- **Developer build** = this repository + `scripts/` + `docker-compose.yml`.
- **Player build** = `packaging/`: freeze the services, bundle the built Nuxt app, write `launcher.py`, make an installer per OS. Push a tag `v1.0.0` and `.github/workflows/release.yml` builds and attaches them to Releases once you finish its TODO step.

## 4. Reports and `.gitignore`
The brief says to ignore `reports/`, but the grader must read `reports/cost_report_<date>.csv`, `.md` and `summary.json`.
`.gitignore` ignores scratch runs; when the final report is ready, add it on purpose:

```bash
git add -f reports/cost_report_2026-12-20.csv reports/cost_report_2026-12-20.md reports/summary.json
```

## 5. Before you hand in
```bash
git log -p | grep -E "sk-|AIza|LLM_API_KEY=."     # Windows: git log -p | findstr sk-
pip-audit -r gateway/requirements.txt            # and each service
(cd web && npm audit)
LLM_PROVIDER=fake docker compose up --build      # page on http://localhost:3100
python evals/run.py --model fake
```
Then: open the repository in a private window, install the Player build on a clean machine, and clone into an empty folder and follow `DEVELOPING.md` word for word.
