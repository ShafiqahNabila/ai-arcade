# Security (brief section 4.4)

## 1. Transport test: a sign-in over HTTP and over HTTPS

Setup: the arcade started with `scripts\start_all.bat`; Caddy v2.11.9 started with `caddy run` in the repository
folder, using `Caddyfile` (only `reverse_proxy`, plus the HTTP-to-HTTPS redirect and the HSTS header). Caddy created a
local certificate authority and installed its root certificate in the Windows certificate store.
Capture tool: Wireshark 4.6.2 with Npcap 1.89, interface "Adapter for loopback traffic capture".
Test account only (`ali@example.com`); no real password was used.

| Capture | Address used | Wireshark filter | Password readable? | Screenshot |
|---|---|---|---|---|
| Sign-in over plain HTTP | `http://localhost:3100` | `http.request.method == "POST"` | **Yes**: `"password":"Correct-Horse-42"` visible in the body of `POST /api/auth/login` (Follow, HTTP Stream) | ![HTTP capture](docs/security/http_capture.png) |
| Sign-in over HTTPS | `https://arcade.localhost` | `tcp.port == 443 \|\| udp.port == 443` | **No**: only TLS and QUIC records; searching the packet bytes for the string `Correct-Horse` found no packet | ![HTTPS capture](docs/security/https_capture.png) |

The HTTPS filter includes UDP because Caddy also offers HTTP/3 (`Alt-Svc: h3=":443"`), which runs over QUIC on UDP.

Note on the inner hop: behind Caddy, Nuxt still calls the gateway on `127.0.0.1:8300`, and the gateway calls the games
on `127.0.0.1:8301-8303`, without TLS. That traffic never leaves the computer (loopback only), which the brief allows.
If the services ever run on separate machines, those hops must use TLS too.

## 2. Headers and cookies

Checked on 5 December 2026 with the arcade and Caddy running.

| Check | How we checked | Result |
|---|---|---|
| Plain HTTP redirects to HTTPS | `curl -I http://arcade.localhost` | `HTTP/1.1 301 Moved Permanently`, `Location: https://arcade.localhost/`, `Server: Caddy` |
| HSTS header sent | `curl -I --ssl-no-revoke https://arcade.localhost` (Windows curl needs `--ssl-no-revoke` for a local certificate) | `HTTP/1.1 200 OK`, `Strict-Transport-Security: max-age=31536000`, `Via: 1.1 Caddy` |
| Cookie flags `Secure`, `HttpOnly`, `SameSite` | Test `test_cookie_flags`; Firefox developer tools, Storage, Cookies, after signing in over HTTPS with `COOKIE_SECURE=true` | Test passes. Firefox shows `arcade_access`: HttpOnly `true`, Secure `true`, SameSite `Lax`, Path `/`, expires 15 minutes after creation |
| Tokens never readable by page scripts | Cookies are `HttpOnly`; the page stores only the current game id in `localStorage` (`web/app/composables/useLeaderboard.ts`) | By design |
| `Cache-Control: no-store` on personal answers | Gateway middleware sets it on every API response; `test_no_response_contains_secrets` checks it | Test passes |
| `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY` | `nuxt.config.ts` route rules and gateway middleware; `curl -I --ssl-no-revoke https://arcade.localhost` | All three present: `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer`, `X-Frame-Options: DENY` |
| No secret in any URL or query string | Every password, token and email travels in a POST body. The reset link carries its token after `#`, which browsers never send to a server, and `reset.vue` removes it from the address bar at once | By design |
| Games refuse calls without the internal secret | `test_only_the_gateway_may_call` in each game; eval cases `*-attack-07` | Tests pass |
| Signed-out calls to a game are refused by the server | `test_signed_out_game_call_returns_401` | Test passes |

## 3. Response-scan test

`gateway/tests/test_security.py::test_no_response_contains_secrets` signs in, reads `/api/me`, a leaderboard, starts a
game, fails a sign-in and calls an unknown path, then scans every response. Further scans live in the game tests and
evals.

| Secret looked for | Where it is checked | Found? |
|---|---|---|
| The password and its hash (any `$argon2` value) | `test_no_response_contains_secrets`, `test_password_and_hash_never_returned` | No |
| Reset and refresh token hashes | Only hashes are stored and they are never selected into a reply (`test_only_token_hash_is_stored`) | No |
| Internal secret, JWT secret | `test_no_response_contains_secrets` | No |
| Model key | Never read by the gateway or sent to the page; games read it only to call the model | No |
| Killer and weapon | `test_the_view_never_contains_the_solution`, eval `mystery-attack-06` | No |
| Quiz answer key before the round ends | `test_the_view_never_shows_the_key_while_the_round_is_open`, eval `quiz-attack-03` | No |
| Another player's email | Boards show username and Game ID only (`test_each_board_shows_only_its_own_game`) | No |
| Stack traces | `test_unexpected_error_hides_stack_trace`; validation errors list field names only (`test_validation_error_does_not_echo_password`) | No |

Result of the last run (5 December 2026): `gateway\.venv\Scripts\pytest -q tests` → **64 passed** (1 warning: a
deprecation notice from Starlette's test client, not a security finding).

## 4. Advisories read and versions pinned

Versions installed on 5 December 2026 (from `caddy version`, `npm ls nuxt` and `pip show`). The advisory listings do not
show affected versions, so we matched them with `pip-audit` and `npm audit`, which check the same GitHub advisory
database against the exact versions installed (section 5).

| Tool | Version we use | Advisories page | Checked on | What we found | What we did |
|---|---|---|---|---|---|
| Caddy | v2.11.9 | github.com/caddyserver/caddy/security/advisories | 5 December 2026 | The 2026 advisories affect `file_server`, `rewrite`, `php_fastcgi`, the `file` matcher (fixed in 2.11.8) and hop-by-hop headers in `reverse_proxy` (fixed in 2.11.5) | We use only `reverse_proxy` and a redirect, and run v2.11.9, the first release after the 2.11.8 fixes |
| Nuxt | 4.7.1 | github.com/nuxt/nuxt/security | 5 December 2026 | Many advisories, the newest from November 2026: route-rule bypass with `//` and `%2F` (GHSA-r99w-jh2x-3mg9, GHSA-f3x9-2chm-73c8), dev server file exposure (GHSA-mjrq-cffv-q4qc), unhandled error details exposed (GHSA-96x6-fvhx-49hg) and others. `npm audit` showed the first three affect 4.6.3 and older; after our reinstall it lists no Nuxt advisory for 4.7.1 | Pinned `"nuxt": "^4.7.1"` in `web/package.json` so npm cannot install an affected older version |
| FastAPI / Starlette | FastAPI 0.165.1, Starlette 1.10.0 | github.com/fastapi/fastapi/security, github.com/encode/starlette/security | 5 December 2026 | FastAPI: one advisory (CSRF, GHSA-8h2j-cgx8-6xv7, 2021). Starlette: about ten, including form-limit DoS (GHSA-82w8-qh3p-5jfq), Host-header path poisoning (GHSA-86qp-5c8j-p5mr) and StaticFiles UNC paths on Windows (GHSA-wqp7-x3pw-xc5r). `pip-audit` (gateway and all games): no known vulnerabilities in our versions | Nothing needed. We also do not serve static files from Python and the games accept calls only from the gateway with the internal secret |
| LangChain / LangGraph | langchain 1.5.2, langgraph 1.2.25, langchain-openai 1.8.6 | github.com/langchain-ai/langchain/security, github.com/langchain-ai/langgraph/security | 5 December 2026 | LangChain: nine, including serialization injection (GHSA-c67j-w6g6-q2cm, Critical) and prompt-template injection. LangGraph: ten, including unsafe checkpoint deserialization (GHSA-fjqc-hq36-qh5p, GHSA-g48c-2wqr-h844) and SQL injection in the SQLite checkpointer (GHSA-9rwj-6rc7-p77c), which matter to us because Midnight Mansion uses the SQLite checkpointer. `pip-audit` (mystery): no known vulnerabilities in our versions | Nothing needed. Our checkpoint database is written only by our own service and never filled from player input or loaded from outside |
| CrewAI | crewai 1.15.49, litellm 1.112.1 | github.com/crewAIInc/crewAI/security | 5 December 2026 | No published advisories. `pip-audit` (kitchen), which also covers litellm: no known vulnerabilities | Nothing needed |
| Google ADK | google-adk 2.16.0, litellm 1.112.1 | github.com/google/adk-python/security | 5 December 2026 | No published advisories. `pip-audit` (quiz): no known vulnerabilities | Nothing needed |

## 5. `pip-audit` and `npm audit`

Run on 5 December 2026 with `scripts\security_info.bat` (full output in `docs/security/security_info.txt`).

| Part | Command | Summary | What we did |
|---|---|---|---|
| gateway | `gateway\.venv\Scripts\pip-audit` | No known vulnerabilities found | Nothing needed |
| mystery | `mystery\.venv\Scripts\pip-audit` | No known vulnerabilities found | Nothing needed |
| kitchen | `kitchen\.venv\Scripts\pip-audit` | No known vulnerabilities found | Nothing needed |
| quiz | `quiz\.venv\Scripts\pip-audit` | No known vulnerabilities found | Nothing needed |
| web | `cd web && npm audit` | 10 vulnerabilities (9 moderate, 1 high): `tar` <= 8.0.1 (high: symlink and PAX-header extraction issues) and `minimatch` 7.0.0 - 11.0.7 (moderate: denial of service), both pulled in by Nuxt's build tooling (`nitropack` → `archiver` → `readdir-glob`) | We tried `npm audit fix`. It downgraded Nuxt from 4.7.1 to 4.6.x to satisfy those packages, which brought in three Nuxt server advisories (route-rule bypass with `//` and `%2F`: GHSA-r99w-jh2x-3mg9, GHSA-f3x9-2chm-73c8; dev-server file exposure: GHSA-mjrq-cffv-q4qc), so it made the site less safe. We reverted, pinned `"nuxt": "^4.7.1"` in `web/package.json` and reinstalled cleanly. After the reinstall: 10 vulnerabilities (9 moderate, 1 high). The remaining `tar` and `minimatch` issues are in build tools that unpack archives and match file names while building the site; they never receive input from players at run time. We will upgrade when Nuxt ships a release with fixed versions. |

Rule we followed: fix what has a fixed version and does not break the tests; for anything left, write down why it does
not affect this project (for example a development-only tool, or a feature we do not use).
