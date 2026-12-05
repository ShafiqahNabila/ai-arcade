# Player build (brief section 10, Build 1)

A person who only wants to play downloads one installer from the **Releases** page. They need nothing installed
first: no Python, Node.js, Docker or terminal.

## What the installer contains

| Part | Where in the installed folder | How it is made |
|---|---|---|
| Portable Python 3.12 | `python/` | A relocatable CPython build fetched by `uv python install` |
| Gateway, mystery, kitchen, quiz | `svc/<name>/code` and `svc/<name>/site` | Each service's code plus its **own** package folder (`pip install --target`), so the frameworks never share versions, the same rule as one virtual environment per service |
| `shared/`, `harness/` | `shared/`, `harness/` | Copied from the repository |
| The web pages | `web/` | `nuxt generate` builds plain HTML, JS and CSS, so no Node.js is needed |
| Web server | `launcher/web_server.py` | Serves the pages and forwards `/api/*` to the gateway with the same allow-list as the Nuxt server route |
| Launcher | `launcher/launcher.py` | The window the player opens (below) |
| Service starter | `launcher/run_service.py` | Starts each service after `site.addsitedir()` on its packages folder, so `.pth` files run (pywin32 needs this on Windows). `build.py` imports each service's main libraries the same way, so a broken package fails the build, not the player's game |

No `.env`, no keys, no database and no test accounts are packaged: `build.py` refuses to build if it finds any.

## What the launcher does
1. **First run:** a window asks for the provider, the model and the **API key**, with a **Test key** button that makes
   one harmless request to the provider. Optional: SMTP server, port, email address and app password for "Forgot
   password". Without them, password reset is off and the sign-in page says so.
2. Saves everything in the player's own settings file (`%APPDATA%\AIArcade\settings.json` on Windows,
   `~/.local/share/ai-arcade/settings.json` on Linux, readable only by that user). It also creates the JWT and
   internal secrets there, unique to this computer.
3. Starts the three games, the gateway and the web server on **127.0.0.1** only, with SQLite in the data folder and
   rate-limit counters **in memory** (one process).
4. Waits for `/api/health`, then **opens the browser** at http://localhost:3100.
5. **Closing the launcher window stops every service.** **Settings...** changes the key or email and restarts.

Data (accounts, results, saved cases, logs) lives in the same data folder, so an update keeps it.

## How to make the installers

**Automatically (recommended):** push a version tag. GitHub Actions builds the Windows and Linux installers on their
own systems and attaches them to a new Release:

```cmd
git tag v1.0.0
git push origin v1.0.0
```

Then open the repository's **Actions** tab to watch, and **Releases** for the files.

**By hand on Windows** (needs uv, Node.js and Inno Setup 6 on the build machine):

```cmd
pip install uv
python packaging\build.py --version 1.0.0
```

Output: `dist\AIArcade-Setup-1.0.0.exe` (Windows) or `dist/AIArcade-linux-1.0.0.tar.gz` (Linux).

## Installing

- **Windows:** run `AIArcade-Setup-<version>.exe`. It installs for the current user (no administrator rights) into
  `%LOCALAPPDATA%\AIArcade`, adds **AI Arcade** to the Start menu, and offers to start it.
- **Linux:** `tar -xzf AIArcade-linux-<version>.tar.gz && sh install.sh`. It installs into
  `~/.local/share/ai-arcade-app`, adds **AI Arcade** to the applications menu and a command `~/.local/bin/ai-arcade`.
