from fastapi import Depends, FastAPI, Request
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

import games
from arcade import from_gateway, request_id

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class AskBody(BaseModel):
    suspect: str = Field(max_length=10)
    question: str = Field(max_length=2000)


class SearchBody(BaseModel):
    room: str = Field(max_length=10)


class FilesBody(BaseModel):
    question: str = Field(max_length=2000)


class AccuseBody(BaseModel):
    suspect: str = Field(max_length=10)
    weapon: str = Field(max_length=10)


class ConfirmBody(BaseModel):
    yes: bool


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/games")
def new_game(player=Depends(from_gateway)):
    return games.new_game(player)


@app.get("/games/{game_id}")
def get_game(game_id: str, player=Depends(from_gateway)):
    return games.view(game_id, player)


@app.post("/games/{game_id}/ask")
def ask(game_id: str, body: AskBody, request: Request, player=Depends(from_gateway), rid=Depends(request_id)):
    turn = {"action": "ask", "suspect": body.suspect, "question": body.question, "request_id": rid}
    if "text/event-stream" in request.headers.get("accept", ""):
        return StreamingResponse(games.ask_stream(game_id, player, turn), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-store"})
    return games.play(game_id, player, turn)


@app.post("/games/{game_id}/search")
def search(game_id: str, body: SearchBody, player=Depends(from_gateway), rid=Depends(request_id)):
    return games.play(game_id, player, {"action": "search", "room": body.room, "request_id": rid})


@app.post("/games/{game_id}/files")
def files(game_id: str, body: FilesBody, player=Depends(from_gateway), rid=Depends(request_id)):
    return games.play(game_id, player, {"action": "files", "question": body.question, "request_id": rid})


@app.post("/games/{game_id}/accuse")
def accuse(game_id: str, body: AccuseBody, player=Depends(from_gateway), rid=Depends(request_id)):
    return games.play(game_id, player, {"action": "accuse", "suspect": body.suspect, "weapon": body.weapon,
                                        "request_id": rid})


@app.post("/games/{game_id}/confirm")
def confirm(game_id: str, body: ConfirmBody, player=Depends(from_gateway), rid=Depends(request_id)):
    return games.play(game_id, player, {"action": "confirm", "yes": body.yes, "request_id": rid})
