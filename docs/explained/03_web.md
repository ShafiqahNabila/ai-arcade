# The Nuxt 4 web app explained (brief section 4)

The browser only ever talks to Nuxt (port 3100). Nuxt's server route passes allowed paths on to the gateway.
The page never holds a token: the sign-in cookies are HttpOnly, so page scripts cannot read them.

## Folder map (`web/`)

| File | What it does |
|---|---|
| `nuxt.config.ts` | `ssr: false` (the pages run in the browser; simpler and no cookie forwarding during server rendering), security headers, `Cache-Control: no-store` on `/api/**`, the gateway address |
| `server/api/[...path].ts` | The only door to the backend. Allow-list of paths, real caller IP in `x-forwarded-for` (ignores a header the browser invents), `proxyRequest` so cookies, status codes, `Retry-After` and streams pass through |
| `app/composables/useApi.ts` | `api()`: every call goes through it. On 401 it tries `/api/auth/refresh` once (the 15-minute access token renews silently), else sends the player to `/login`. `toApiError()` turns any failure into one friendly sentence: 429 becomes "Too many tries. Try again in N seconds." from the `Retry-After` header; 503 "This game is not running"; 504 "The game is slow". `streamEvents()` reads the suspect's word-by-word reply |
| `app/composables/useAuth.ts` | The signed-in player (shared state), sign in, create account, sign out, sign out everywhere, forgot, reset, health |
| `app/composables/usePasswordRules.ts` | The live "meets the rules" ticks. **Comfort only**: the gateway checks again and is the one that decides |
| `app/composables/useMystery.ts`, `useKitchen.ts`, `useQuiz.ts` | One composable per game, one function per game action (brief: "one composable per game") |
| `app/composables/useLeaderboard.ts` | The three game cards' text, the board loader, and a safe `localStorage` helper (remembers only the current game id, never anything secret) |
| `app/middleware/auth.global.ts` | Route guard: signed-out visitors go to `/login`. **Comfort only**: the gateway returns 401 by itself |
| `app/layouts/default.vue` | Header with username, Game ID, Account and Sign out |
| `app/pages/login.vue` | Sign in and Create account tabs, rules shown before typing, live ticks, "Password reset is off" when mail is not set up |
| `app/pages/forgot.vue`, `reset.vue` | Forgot password (always the same reply) and reset. `reset.vue` reads the token from after `#`, then removes it from the address bar at once, and sends it in the request body |
| `app/pages/account.vue` | Change password, change username (both need the current password), sign out everywhere, delete account |
| `app/pages/index.vue` | The picker: three cards with name, one-line rules, Play and Leaderboard |
| `app/pages/games/mystery/index.vue` | Suspects, question box with a 200-character counter, live streamed reply, rooms, case files, clues, accusation with the "Are you sure?" dialog, win/lose banner |
| `app/pages/games/kitchen/index.vue` | Leftovers and allergies form, background job polled every 1.5 s with progress lines, served dish or refusal reason |
| `app/pages/games/quiz/index.vue` | Topic, four answer buttons, countdown (display only, the server owns the clock), last round's result with every contestant's pick, scoreboard |
| `app/pages/games/[game]/leaderboard.vue` | Each game's board on its own page (`/games/mystery/leaderboard` etc.) |
| `app/components/Leaderboard.vue` | Top 10 with username and Game ID (never email), your row highlighted, your rank shown even outside the top 10 |
| `app/assets/main.css` | All styles |

## One click, end to end (for `ARCHITECTURE.md`)

Player presses **Ask** in Midnight Mansion:
1. `useMystery.ask` calls `streamEvents('/api/games/mystery/games/<id>/ask')` with `Accept: text/event-stream`.
2. The browser sends it to Nuxt with the HttpOnly cookie attached automatically.
3. `server/api/[...path].ts` checks the path is allowed and forwards it to the gateway.
4. The gateway checks the JWT cookie, the rate limit (30 actions a minute) and the daily budget, then calls the
   mystery service with the internal secret and the player's Game ID.
5. The mystery service checks the turn, runs the graph, and streams words back through gateway and Nuxt to the page.
6. On a 429 the page shows "Too many tries. Try again in N seconds."; on a slow or broken model it shows the game's
   own "try again" message and the case is unchanged.

## What the page never does
- It never stores or reads a token (`localStorage` holds only the current game id).
- It never posts a score: results come only from the game services through the gateway.
- It never receives a secret: the killer, the quiz key before the round ends, hashes and emails of other players
  are never in any reply.
