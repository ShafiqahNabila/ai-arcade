from fastapi import Depends, FastAPI

import games
from arcade import from_gateway

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/games")
def new_game(player=Depends(from_gateway)):
    raise NotImplementedError


@app.get("/games/{game_id}")
def get_game(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/ask")
async def ask(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/search")
def search(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/files")
def files(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/accuse")
def accuse(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError


@app.post("/games/{game_id}/confirm")
def confirm(game_id: str, player=Depends(from_gateway)):
    raise NotImplementedError
