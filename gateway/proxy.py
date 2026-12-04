import re

import httpx
from fastapi import HTTPException
from fastapi.responses import StreamingResponse

from arcade import setting

SERVICES = {
    "mystery": setting("MYSTERY_URL", "http://127.0.0.1:8301"),
    "kitchen": setting("KITCHEN_URL", "http://127.0.0.1:8302"),
    "quiz": setting("QUIZ_URL", "http://127.0.0.1:8303"),
}
INTERNAL_SECRET = setting("INTERNAL_SECRET")
TIMEOUT_SECONDS = 60
ALLOWED_PATHS = {
    "mystery": ["games", "games/{id}", "games/{id}/ask", "games/{id}/search", "games/{id}/files",
                "games/{id}/accuse", "games/{id}/confirm"],
    "kitchen": ["orders", "orders/{id}", "orders/{id}/cook"],
    "quiz": ["games", "games/{id}", "games/{id}/answer", "games/{id}/next"],
}
NEW_GAME_PATH = {"mystery": "games", "kitchen": "orders", "quiz": "games"}
ID_PATTERN = r"[A-Za-z0-9_\-]{1,64}"
PASS_THROUGH = {400, 404, 409, 422, 429}


def _compile(path):
    return re.compile(ID_PATTERN.join(re.escape(part) for part in path.split("{id}")))


PATTERNS = {game: [_compile(path) for path in paths] for game, paths in ALLOWED_PATHS.items()}


def allowed(game, path):
    return any(pattern.fullmatch(path) for pattern in PATTERNS.get(game, []))


async def forward(game, path, method, player, body, request_id="", accept=""):
    if game not in SERVICES or not allowed(game, path):
        raise HTTPException(404, "Not found.")
    headers = {"x-internal-secret": INTERNAL_SECRET, "x-player-id": player.game_id, "x-request-id": request_id or "",
               "accept": "text/event-stream" if "text/event-stream" in (accept or "") else "application/json"}
    client = httpx.AsyncClient(timeout=TIMEOUT_SECONDS)
    try:
        outgoing = client.build_request(method, f"{SERVICES[game]}/{path}", headers=headers,
                                        json=body if method == "POST" else None)
        response = await client.send(outgoing, stream=True)
    except httpx.TimeoutException:
        await client.aclose()
        raise HTTPException(504, "The game took too long to answer. Please try again.")
    except httpx.HTTPError:
        await client.aclose()
        raise HTTPException(503, "This game is not running right now.")

    if response.status_code == 200 and response.headers.get("content-type", "").startswith("text/event-stream"):
        async def relay():
            try:
                async for chunk in response.aiter_raw():
                    yield chunk
            finally:
                await response.aclose()
                await client.aclose()
        return StreamingResponse(relay(), media_type="text/event-stream", headers={"Cache-Control": "no-store"})

    try:
        await response.aread()
    except httpx.TimeoutException:
        raise HTTPException(504, "The game took too long to answer. Please try again.")
    finally:
        await response.aclose()
        await client.aclose()

    try:
        data = response.json()
    except ValueError:
        raise HTTPException(502, "The game had a problem. Your game is safe; please try again.")
    if response.status_code >= 400:
        if response.status_code in PASS_THROUGH and isinstance(data, dict):
            message = data.get("message") or data.get("detail")
            raise HTTPException(response.status_code, message if isinstance(message, str) else "That move is not allowed.")
        raise HTTPException(502, "The game had a problem. Your game is safe; please try again.")
    return data
