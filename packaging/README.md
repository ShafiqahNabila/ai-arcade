# Player build (brief section 10, Build 1)

Goal: one installer for Windows and one for Linux. The player needs nothing installed first.

## What the installer bundles

| Piece | How |
|---|---|
| Python runtime + the four services | Freeze each service (for example PyInstaller, one folder per service, so each keeps its own dependencies) |
| Built Nuxt 4 pages | `npm run build` in `web/`, ship `.output/` with a bundled Node runtime, or generate static pages and let the launcher serve them |
| Launcher | `launcher.py`: first-run pop-up, start every service on `127.0.0.1`, open the browser, stop everything when its window closes |
| Database | SQLite file in the player's data folder (`DATABASE_URL=sqlite:///...`) |
| Rate limits | In memory, single process. Say so in the README |
| Installer | Windows: Inno Setup or NSIS. Linux: AppImage or .deb |

## Rules

1. No key, no test accounts, no developer data inside the installer.
2. Settings and data live in the player's own folder (Windows `%APPDATA%\AIArcade`, Linux `~/.local/share/ai-arcade`), so an update keeps them.
3. Build each installer on its own system. `.github/workflows/release.yml` does both when you push a tag like `v1.0.0`.
