# Gateway explained (handout Stages 2, 3, 7 and part of 11)

Read this beside the code. Each section says what the file does, why, and which brief rule it meets.

## `gateway/config.py`: the dials
All numbers a marker may ask about are here: password length 10 to 256, reserved and offensive username parts,
common passwords, reset link life (30 min), token lifetimes (15 min access, 7 days refresh), every rate limit as
`(how many, per seconds)`. `poll` (120/min) is separate from `action` (30/min) because the Fridge Wars page polls job
progress every second or two and must not hit the action limit. `sensitive` limits password-checking routes
(change password, change username, delete account) so they cannot be used to guess a password.

## `gateway/db.py`: tables
- `users`: two **expression indexes** on `lower(email)` and `lower(username)` make the *database* refuse duplicates
  in any capitals, even when two people sign up at the same moment (brief 4.1).
- `reset_tokens` and `refresh_tokens` store only **SHA-256 hashes** of tokens. A database leak gives nothing usable.
- `token_version` on the user: adding 1 kills every access token at once (sign out everywhere, password reset).
- SQLite works too (`DATABASE_URL=sqlite:///./arcade.db`) for the Player build and for tests. `aware()` fixes
  SQLite returning dates without a time zone.

## `gateway/accounts.py`: account rules
- `check_username`: `re.fullmatch` (whole string), then lowercase comparison with reserved names and blocked parts.
- `check_password`: one message per rule, compared in lowercase.
- `register`: order is clean email, check username, check password, compare boxes, **then** hash with Argon2
  (random salt is built into Argon2). A duplicate becomes a friendly 409.
- `login`: an unknown email still runs one Argon2 verify against `DUMMY_HASH`, so it takes the same time as a wrong
  password, and both give exactly `"Email or password is wrong."`. Argon2's verify compares in constant time.
- `request_reset`: always silent. If the user exists, a 32-byte random token is made, only its hash saved, and the
  mail is sent **in a background thread**, because waiting for the mail server would make "account exists" slower
  and so detectable.
- `reset_password`: refuses unknown, used or expired tokens. It checks the new password **before** using up the
  token (a weak password does not burn the link). Marking the token used is one `UPDATE ... WHERE used_at IS NULL`
  so two clicks at once cannot both succeed. Then `revoke_player` signs out every session.
- `change_password`, `change_username`, `delete_account`: each needs the current password.
  Deleting removes results first, so the player disappears from every board.

## `gateway/mailer.py`
The link is `SITE_URL/reset#token=...`. The part after `#` is never sent to any server, so the token cannot land in
server logs (brief 4.4 "nothing secret in an address"). With `SMTP_HOST` empty, mail is off and `/api/health`
reports `password_reset: false` so the page can show "Password reset is off".

## `gateway/security.py`: JWT and sessions
- Refuses to start if `JWT_SECRET` is under 32 bytes.
- `make_access_token`: claims `sub, iat, exp, jti, role, ver`. No email, no key (the payload is readable).
- `read_token`: `algorithms=["HS256"]` is the line that refuses `alg: none` and any other algorithm.
- Refresh tokens rotate: every use marks the old one used and issues a new one **in the same family**. If a used one
  comes back, someone copied it, so the whole family is cancelled.
- `current_player`: cookie, then signature and expiry, then the revoked-`jti` list, then "player still exists", then
  `ver == token_version`. Every game route depends on it.
- Cookies: `HttpOnly`, `SameSite=Lax`, `Secure` (unless `COOKIE_SECURE=false`). The refresh cookie has path
  `/api/auth`, so it travels only to the refresh and logout calls.

## `gateway/limits.py`: server-side rate limits
- **Sliding window**: keep the time of each hit; the window is the last N seconds. In Redis that is a sorted set per
  key, so every gateway worker shares the count. Without `REDIS_URL` it falls back to an in-memory store, which is
  correct only for one process (the Player build), and the gateway logs a warning saying so.
- `check` and `hit` are separate so that sign-in counts **failures only** (5 per 15 minutes per IP + email).
- The 429 carries `Retry-After` = seconds until the oldest hit leaves the window.
- `take_daily_model_action`: a daily counter per player; the Retry-After is the time until midnight UTC.
- `revoke_jti` and `is_revoked`: the sign-out list, kept only until the token would have expired anyway.

## `gateway/proxy.py`: the front door to the games
- `ALLOWED_PATHS` lists everything a player can reach; `{id}` becomes `[A-Za-z0-9_-]{1,64}`, so `..` and extra
  slashes never match. Anything else is 404.
- `forward` adds `x-internal-secret`, `x-player-id` (the public Game ID, never the email) and `x-request-id`.
- Streams (`text/event-stream`, the suspect's word-by-word reply) are relayed as they arrive.
- Failures become one shape: game down 503, too slow 504, game crash 502 ("Your game is safe"). Only safe game
  messages (400, 404, 409, 422, 429) are passed on, so a game's internals never reach the page.

## `gateway/results.py`: one leaderboard per game
- `game_ref` is unique (`"quiz:<game id>"`), so the same finished game is counted once even if reported twice.
- Ranking rules: Mystery most `won`, then fewest questions on solved cases; Kitchen highest total critic score of
  `served` dishes, then fewest redos; Quiz most points, then most games. Rows show username and Game ID only, plus
  the asking player's own rank. Cached 30 s, cleared when a result is recorded or a player is deleted/renamed.

## `gateway/main.py`: the routes
- Middleware on every request: new request ID, `Cache-Control: no-store`, `nosniff`, one JSON log line.
- One error shape everywhere: `{"message": "...", "code": "..."}`. Validation errors list only **field names**
  (FastAPI's default would echo the submitted password back). Unexpected errors return a plain message, never a
  stack trace.
- `client_ip`: trusts `X-Forwarded-For` only when the direct caller is your own proxy (`TRUSTED_PROXIES`).
- Results: there is **no route that accepts a score**. When a game service's reply contains a `finished` block,
  the gateway records it for the signed-in player. That is the only way onto a board.

## Contract for the game services (used in the next steps)
When a game ends, the game service's JSON reply includes:
```json
{"finished": {"ref": "<game id>", "outcome": "won|lost|served|refused|finished", "points": 0, "effort": 0}}
```
| Game | points | effort |
|---|---|---|
| mystery | 1 if solved | questions used |
| kitchen | critic score of the served dish | redos used |
| quiz | points of the game | 0 |

## `web/server/api/[...path].ts`
The browser only ever talks to Nuxt. This route allows only the listed paths, sets `x-forwarded-for` to the real
caller (ignoring whatever the browser sent, unless the request came through your own Caddy on this machine), and
uses `proxyRequest` so cookies, status codes, `Retry-After` and streams pass through unchanged.

## Tests (`gateway/tests/`)
`test_rules.py` (username/password rules), `test_accounts.py` (every row of brief 4.1),
`test_security.py` (4.2 rate limits and JWT, 4.3 boards, 4.4 response scan). `conftest.py` sets up a temporary
SQLite database and in-memory limits, so the tests need no Docker.
