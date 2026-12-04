import threading

from fastapi import Depends, FastAPI, HTTPException
from pydantic import BaseModel, Field

import rules
from arcade import from_gateway, request_id
from engine import Game
from logs import log_event

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)

GAMES = {}
OWNERS = {}
LOCK = threading.Lock()


class NewGameBody(BaseModel):
    topic: str = Field(default=rules.DEFAULT_TOPIC, max_length=200)


class AnswerBody(BaseModel):
    choice: int


def owned(game_id, player):
    game = GAMES.get(game_id)
    if game is None or OWNERS.get(game_id) != player:
        raise HTTPException(404, "No such game.")
    return game


def moves(action):
    try:
        return action()
    except rules.BadMove as error:
        raise HTTPException(409, str(error))


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/games")
def new_game(body: NewGameBody | None = None, player=Depends(from_gateway), rid=Depends(request_id)):
    try:
        game = Game((body or NewGameBody()).topic, [player])
    except rules.BadMove as error:
        log_event("warning", "input_rejected", rid, game="quiz", reason=str(error))
        raise HTTPException(400, str(error))
    game.request_id = rid
    with LOCK:
        GAMES[game.id] = game
        OWNERS[game.id] = player
    return moves(game.next_round)


@app.get("/games/{game_id}")
def get_game(game_id: str, player=Depends(from_gateway)):
    return owned(game_id, player).view()


@app.post("/games/{game_id}/answer")
def answer(game_id: str, body: AnswerBody, player=Depends(from_gateway), rid=Depends(request_id)):
    game = owned(game_id, player)
    game.request_id = rid
    return moves(lambda: game.answer(player, body.choice))


@app.post("/games/{game_id}/next")
def next_round(game_id: str, player=Depends(from_gateway), rid=Depends(request_id)):
    game = owned(game_id, player)
    game.request_id = rid

    def step():
        with game.lock:
            if game.state == "asking":
                if not game.time_is_up():
                    raise rules.BadMove("The round is still open. Answer, or wait for the timer.")
                game.finish_round()
            if game.state == "finished":
                return game.view()
            return game.next_round()

    return moves(step)
