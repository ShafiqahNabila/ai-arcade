# Security (brief section 4.4)

## 1. Transport test: HTTP versus HTTPS

| Capture | Tool and interface | Password readable? | Screenshot |
|---|---|---|---|
| Sign-in over `http://localhost:3100` | TODO (Wireshark on `lo` / `lo0` / Npcap loopback) | TODO (should be yes) | `docs/security/http_capture.png` |
| Sign-in over `https://arcade.localhost` | TODO | TODO (should be no) | `docs/security/https_capture.png` |

## 2. Headers and cookies

| Check | Result |
|---|---|
| HTTP redirects to HTTPS | TODO |
| `Strict-Transport-Security` sent | TODO |
| Cookie flags `Secure`, `HttpOnly`, `SameSite` | TODO |
| `Cache-Control: no-store` on personal answers | TODO |
| No secret in any URL or query string | TODO |

## 3. Response-scan test

| Secret looked for | Found in any response? | Test |
|---|---|---|
| Password and password hash | TODO | TODO |
| Reset and refresh token hashes | TODO | TODO |
| Internal secret | TODO | TODO |
| Model key | TODO | TODO |
| Killer and weapon | TODO | TODO |
| Quiz answer key (before round ends) | TODO | TODO |
| Another player's email | TODO | TODO |
| Stack traces | TODO | TODO |

## 4. Advisories read and versions pinned

| Tool | Version pinned | Advisories page checked on | What we found | What we did |
|---|---|---|---|---|
| Caddy | TODO (2.11.9 or newer) | TODO | TODO | TODO |
| Nuxt | TODO | TODO | TODO | TODO |
| FastAPI | TODO | TODO | TODO | TODO |
| LangChain / LangGraph | TODO | TODO | TODO | TODO |
| CrewAI | TODO | TODO | TODO | TODO |
| Google ADK | TODO | TODO | TODO | TODO |

## 5. `pip-audit` and `npm audit`

TODO: paste the summary output and what you fixed.
