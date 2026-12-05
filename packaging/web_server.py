"""Player build web server: serves the pre-built Nuxt pages and forwards /api/* to the gateway.

It does the same job as web/server/api/[...path].ts does in the Developer build (same allow-list, the real caller
in x-forwarded-for, cookies and streams passed through), so the Player build needs no Node.js.
"""
import os
import re
from pathlib import Path

import httpx
import uvicorn
from starlette.applications import Starlette
from starlette.responses import FileResponse, JSONResponse, StreamingResponse
from starlette.routing import Route

GATEWAY = os.environ.get("GATEWAY_URL", "http://127.0.0.1:8300")
WEB_DIR = Path(os.environ.get("WEB_DIR", Path(__file__).resolve().parent.parent / "web")).resolve()
PORT = int(os.environ.get("WEB_PORT", "3100"))
ALLOWED = [re.compile(pattern) for pattern in (
    r"health",
    r"auth/(register|login|logout|logout-everywhere|refresh|forgot|reset)",
    r"me(/(password|username|delete))?",
    r"games/(mystery|kitchen|quiz)/[A-Za-z0-9_\-/]+",
    r"leaderboard/(mystery|kitchen|quiz)",
)]
HOP_BY_HOP = {"connection", "keep-alive", "transfer-encoding", "te", "trailer", "upgrade", "proxy-authorization",
              "proxy-authenticate", "host", "content-length", "x-forwarded-for"}
SECURITY = {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY"}
client = httpx.AsyncClient(timeout=120)


def problem(status, message, code):
    return JSONResponse({"message": message, "code": code}, status_code=status,
                        headers={**SECURITY, "Cache-Control": "no-store"})


async def api(request):
    path = request.path_params["path"]
    if ".." in path or not any(rule.fullmatch(path) for rule in ALLOWED):
        return problem(404, "Not found", "not_found")
    headers = {key: value for key, value in request.headers.items() if key.lower() not in HOP_BY_HOP}
    headers["x-forwarded-for"] = request.client.host if request.client else "127.0.0.1"
    body = await request.body()
    outgoing = client.build_request(request.method, f"{GATEWAY}/api/{path}", headers=headers, content=body or None)
    try:
        reply = await client.send(outgoing, stream=True)
    except httpx.HTTPError:
        return problem(503, "Cannot reach the arcade. Is it running?", "game_down")

    async def relay():
        try:
            async for chunk in reply.aiter_raw():
                yield chunk
        finally:
            await reply.aclose()

    response = StreamingResponse(relay(), status_code=reply.status_code)
    for key, value in reply.headers.multi_items():
        if key.lower() not in HOP_BY_HOP:
            response.raw_headers.append((key.lower().encode("latin-1"), value.encode("latin-1")))
    for key, value in SECURITY.items():
        response.headers[key] = value
    response.headers["Cache-Control"] = "no-store"
    return response


def spa_fallback():
    for name in ("200.html", "index.html"):
        if (WEB_DIR / name).is_file():
            return WEB_DIR / name
    return None


async def page(request):
    target = (WEB_DIR / request.path_params.get("path", "")).resolve()
    if target == WEB_DIR or WEB_DIR in target.parents:
        if target.is_file():
            return FileResponse(target, headers=SECURITY)
        if (target / "index.html").is_file():
            return FileResponse(target / "index.html", headers=SECURITY)
    fallback = spa_fallback()
    if fallback is None:
        return problem(500, "The web pages are missing from this installation.", "server_error")
    return FileResponse(fallback, headers=SECURITY)


app = Starlette(routes=[
    Route("/api/{path:path}", api, methods=["GET", "POST"]),
    Route("/{path:path}", page, methods=["GET", "HEAD"]),
])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="warning")
