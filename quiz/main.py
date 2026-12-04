from fastapi import Depends, FastAPI

import engine
from arcade import from_gateway

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

GAMES = {}


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/games")
def new_game(player=Depends(from_gateway)):
    raise NotImplementedError


@app.get("/games/{game_id}")
def get_game(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/answer")
def answer(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/next")
def next_round(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError
