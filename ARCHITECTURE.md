# Architecture

## Diagram

```
Browser --HTTPS--> Caddy (arcade.localhost) --> Nuxt 4 :3100 (pages + server/api)
                                                   |
                                                   v
                                    FastAPI gateway :8300 (accounts, JWT, limits, results, boards)
                                     |        |        |               |         |
                         x-internal-secret + x-player-id + x-request-id   PostgreSQL   Redis
                                     v        v        v
                              mystery :8301  kitchen :8302  quiz :8303  --> model API (cloud)
```

## Request path for one click

TODO: walk through "player presses Ask" from browser to model and back.

1. Browser ->
2. Nuxt server route ->
3. Gateway: cookie -> JWT check -> rate limit -> forward ->
4. Game service: `from_gateway` -> ...
5. Model ->
6. Back to the page

## Front end to back end connection (brief section 10)

| Step | What happens |
|---|---|
| Browser asks Nuxt | TODO |
| Nuxt passes allowed paths to the gateway | TODO |
| How the cookie travels | TODO |
| Gateway checks JWT and rate limit | TODO |
| Gateway forwards player ID to the right game | TODO |
| What comes back | TODO |

## Failure paths

| Failure | What the gateway returns | What the player sees |
|---|---|---|
| Rate limit hit | 429 + `Retry-After` | TODO |
| Model slow / timeout | TODO | TODO |
| Game service down | TODO | TODO |
| Game error | TODO | TODO |

## Endpoints

| Method | Path (page side) | Gateway | Game service |
|---|---|---|---|
| POST | `/api/auth/register` | yes | - |
| POST | `/api/auth/login` | yes | - |
| POST | `/api/auth/refresh` | yes | - |
| POST | `/api/auth/logout` | yes | - |
| POST | `/api/auth/logout-everywhere` | yes | - |
| POST | `/api/auth/forgot` | yes | - |
| POST | `/api/auth/reset` | yes | - |
| GET | `/api/me` | yes | - |
| POST | `/api/me/password`, `/api/me/username`, `/api/me/delete` | yes | - |
| GET | `/api/health` | yes | each `/health` |
| POST | `/api/games/mystery/games` | forward | `POST /games` |
| GET | `/api/games/mystery/games/{id}` | forward | `GET /games/{id}` |
| POST | `/api/games/mystery/games/{id}/ask` (also `search`, `files`, `accuse`, `confirm`) | forward | same |
| POST | `/api/games/kitchen/orders` | forward | `POST /orders` |
| GET | `/api/games/kitchen/orders/{id}` | forward | `GET /orders/{id}` |
| POST | `/api/games/kitchen/orders/{id}/cook` | forward | `POST /orders/{id}/cook` |
| POST | `/api/games/quiz/games` | forward | `POST /games` |
| GET | `/api/games/quiz/games/{id}` | forward | `GET /games/{id}` |
| POST | `/api/games/quiz/games/{id}/answer`, `/next` | forward | same |
| GET | `/api/leaderboard/{game}` | yes | - |

Results are never posted by the page: the gateway records them from the game service's reply when a game ends.
