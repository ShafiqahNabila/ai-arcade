# Architecture

## Diagram

```
                 HTTPS (Caddy, demo)            same computer only
Browser ──────────────► Nuxt 4 :3100 ─────────────────► FastAPI gateway :8300 ──────► PostgreSQL / SQLite
 pages, composables      server/api/[...path].ts         accounts, JWT, rate limits,    (users, tokens, results)
 HttpOnly cookies only   allow-list + proxyRequest       results, leaderboards   ─────► Redis / in-memory
                                                              │                         (rate limits, revoked jti)
                                   x-internal-secret,         │
                                   x-player-id (Game ID),     │
                                   x-request-id               ▼
                         ┌────────────────────────┬────────────────────────┬────────────────────────┐
                         │ mystery :8301          │ kitchen :8302          │ quiz :8303             │
                         │ LangChain + LangGraph  │ CrewAI                 │ Google ADK             │
                         │ SQLite checkpointer    │ background jobs        │ in-memory games        │
                         └───────────┬────────────┴───────────┬────────────┴───────────┬────────────┘
                                     └──────────── model API (OpenAI, key only in .env) ─┘
```

Every game service listens on `127.0.0.1` (in Docker: inside a private network with no published port) and refuses
any call without the internal secret.

## The request path for one click

The player presses **Ask** in Midnight Mansion:

| # | Where | What happens |
|---|---|---|
| 1 | Browser, `useMystery.ask` | `POST /api/games/mystery/games/<id>/ask` with `{"suspect","question"}` and `Accept: text/event-stream`. The HttpOnly `arcade_access` cookie is attached by the browser; page scripts cannot read it |
| 2 | Nuxt, `server/api/[...path].ts` | The path is on the allow-list. Sets `x-forwarded-for` to the real caller (ignores what the browser sent) and forwards with `proxyRequest`, which passes cookies, status, headers and the stream through |
| 3 | Gateway, `main.game_call` | Middleware gives the request an ID. `current_player`: cookie, signature, expiry, not revoked, player exists, token version matches. Rate limits: `action` 30 a minute per player, daily model budget. Body under 10 kB |
| 4 | Gateway, `proxy.forward` | Path checked again against `ALLOWED_PATHS`, then sent to `http://127.0.0.1:8301/games/<id>/ask` with `x-internal-secret`, `x-player-id: TQ-...`, `x-request-id`, 60 s timeout |
| 5 | Mystery, `main.ask` | `from_gateway` checks the secret. `games.check_turn`: owner, case open, no pending accusation, questions left, budget, input cleaned |
| 6 | Mystery, LangGraph | `route` sends the turn to `interrogate`, which builds the suspect prompt (never the solution) and streams the model's reply through the stream writer. The checkpointer saves the new state |
| 7 | Model | OpenAI streams words back; token counts come with the reply and are logged and recorded |
| 8 | Back to the page | Each word travels as `data: {"type":"word"}` through gateway and Nuxt; the last event `{"type":"done","game":{...}}` carries the new case view. If a reply carries a `finished` block, the gateway records the result for the leaderboard |

## Front end to back end connection

| Step | What happens |
|---|---|
| Browser asks Nuxt | Every call goes to the same origin (`/api/...` on port 3100) through `useApi.api()` or `streamEvents()`. Nothing in the page talks to the gateway or a game directly |
| Nuxt passes allowed paths to the gateway | `server/api/[...path].ts` matches the path against five patterns (health, auth, me, games, leaderboard); anything else is 404 before it leaves Nuxt |
| How the cookie travels | The gateway sets `arcade_access` (path `/`, 15 min) and `arcade_refresh` (path `/api/auth`, 7 days), both `HttpOnly`, `SameSite=Lax`, `Secure`. The browser returns them to Nuxt, Nuxt passes them on unchanged |
| Gateway checks the JWT and the rate limit | `security.current_player` (HS256 only, required claims, revoked `jti` list, token version) and `limits.take` (sliding window in Redis or memory). On 401 the page calls `/api/auth/refresh` once (the refresh token is rotated), then retries |
| Gateway forwards the player ID to the right game | `proxy.SERVICES[game]` plus the internal secret and the player's public Game ID (never the email) |
| What comes back | The game's JSON or stream; the gateway adds `x-request-id` and `Cache-Control: no-store`, records any `finished` result, and returns errors in one shape `{"message","code"}` |

## Failure paths

| Failure | Gateway returns | The player sees |
|---|---|---|
| Not signed in, or session expired and refresh failed | 401 `signed_out` | Sent to the sign-in page |
| Rate limit hit | 429 with `Retry-After: N` | "Too many tries. Try again in N seconds." |
| Daily model budget used | 429 with seconds until midnight UTC | "Today's play budget is used up. Come back tomorrow." |
| Game service not running | 503 `game_down` | "This game is not running right now." |
| Model or game too slow (over 60 s) | 504 `game_slow` | "The game is slow right now. Please try again." |
| Model fails inside a turn | Game returns 503, passed on as 502 | "The game had a problem. Your game is safe; please try again." (state unchanged) |
| Move not allowed (closed case, second answer...) | 409 with the game's message | That message, for example "This case is closed." |
| Unexpected error anywhere in the gateway | 500 `server_error`, never a stack trace | "Something went wrong on our side. Please try again." |

## Endpoints

| Method | Page path (Nuxt and gateway) | Game service |
|---|---|---|
| GET | `/api/health` | each `/health` |
| POST | `/api/auth/register`, `/api/auth/login`, `/api/auth/refresh`, `/api/auth/logout`, `/api/auth/logout-everywhere` | - |
| POST | `/api/auth/forgot`, `/api/auth/reset` | - |
| GET | `/api/me` | - |
| POST | `/api/me/password`, `/api/me/username`, `/api/me/delete` | - |
| POST | `/api/games/mystery/games` | `POST /games` |
| GET | `/api/games/mystery/games/{id}` | `GET /games/{id}` |
| POST | `/api/games/mystery/games/{id}/ask` (stream or JSON), `/search`, `/files`, `/accuse`, `/confirm` | same paths |
| POST | `/api/games/kitchen/orders` | `POST /orders` |
| GET | `/api/games/kitchen/orders/{id}` | `GET /orders/{id}` |
| POST | `/api/games/kitchen/orders/{id}/cook` | `POST /orders/{id}/cook` |
| POST | `/api/games/quiz/games` | `POST /games` |
| GET | `/api/games/quiz/games/{id}` | `GET /games/{id}` |
| POST | `/api/games/quiz/games/{id}/answer`, `/next` | same paths |
| GET | `/api/leaderboard/{mystery,kitchen,quiz}` | - |

There is no endpoint that accepts a score. Results reach a leaderboard only through a game service's `finished` block,
read by the gateway.
