import httpx
from fastapi import HTTPException

from arcade import setting

SERVICES = {
    "mystery": setting("MYSTERY_URL", "http://127.0.0.1:8301"),
    "kitchen": setting("KITCHEN_URL", "http://127.0.0.1:8302"),
    "quiz": setting("QUIZ_URL", "http://127.0.0.1:8303"),
}
INTERNAL_SECRET = setting("INTERNAL_SECRET")
TIMEOUT_SECONDS = 60
ALLOWED_PATHS = {
    "mystery": ["games", "games/{id}", "games/{id}/ask", "games/{id}/search", "games/{id}/files", "games/{id}/accuse", "games/{id}/confirm"],
    "kitchen": ["orders", "orders/{id}", "orders/{id}/cook"],
    "quiz": ["games", "games/{id}", "games/{id}/answer", "games/{id}/next"],
}


async def forward(game, path, method, player, body):
    raise NotImplementedError


def allowed(game, path):
    raise NotImplementedError
