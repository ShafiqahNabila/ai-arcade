import json
import os
import sqlite3
import threading
import uuid
from pathlib import Path

from fastapi import HTTPException
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command

import case
import guard
from graph import build_graph
from logs import log_event

DB_PATH = Path(os.environ.get("MYSTERY_DB", "") or Path(__file__).parent / "checkpoints" / "mystery.db")
DEFAULTS = {"history": [], "clues": [], "searched": [], "questions_used": 0, "tokens_used": 0, "steps": 0,
            "status": "playing"}
MODEL_FAILED = "The model did not answer in time. Your case is unchanged; please try again."

_registry_lock = threading.Lock()
_game_locks = {}
_conn = None
_graph = None


def open_store():
    global _conn, _graph
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    _conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    _conn.execute("CREATE TABLE IF NOT EXISTS games (id TEXT PRIMARY KEY, owner TEXT NOT NULL)")
    _conn.commit()
    _graph = build_graph(SqliteSaver(_conn))


def restart():
    if _conn is not None:
        _conn.close()
    open_store()


open_store()


def lock_for(game_id):
    with _registry_lock:
        return _game_locks.setdefault(game_id, threading.RLock())


def config(game_id):
    return {"configurable": {"thread_id": game_id}}


def check_owner(game_id, player_id):
    with _registry_lock:
        row = _conn.execute("SELECT owner FROM games WHERE id = ?", (game_id,)).fetchone()
    if row is None or row[0] != player_id:
        raise HTTPException(404, "No such game.")


def snapshot(game_id):
    state = _graph.get_state(config(game_id))
    values = {**DEFAULTS, **(state.values or {})}
    pending = None
    for task in state.tasks or ():
        for item in getattr(task, "interrupts", ()) or ():
            pending = item.value
    return values, pending


def new_game(player_id):
    game_id = uuid.uuid4().hex
    with _registry_lock:
        _conn.execute("INSERT INTO games (id, owner) VALUES (?, ?)", (game_id, player_id))
        _conn.commit()
    log_event("info", "game_started", None, game="mystery", game_ref=game_id, player=player_id)
    return view(game_id, player_id)


def view(game_id, player_id):
    check_owner(game_id, player_id)
    values, pending = snapshot(game_id)
    result = {
        "id": game_id,
        **case.public_view(),
        "history": values["history"][-80:],
        "clues": case.clue_texts(values["clues"]),
        "searched": values["searched"],
        "questions_left": max(0, case.MAX_QUESTIONS - values["questions_used"]),
        "status": values["status"],
        "pending": {"question": pending["question"]} if pending else None,
    }
    if values["status"] in ("won", "lost"):
        result["finished"] = {"ref": game_id, "outcome": values["status"],
                              "points": 1 if values["status"] == "won" else 0,
                              "effort": values["questions_used"]}
    return result


def check_turn(game_id, player_id, turn):
    check_owner(game_id, player_id)
    values, pending = snapshot(game_id)
    action = turn["action"]
    if values["status"] != "playing":
        raise HTTPException(409, "This case is closed.")
    if pending and action != "confirm":
        raise HTTPException(409, "Answer the 'Are you sure?' question first.")
    if action == "confirm" and not pending:
        raise HTTPException(409, "There is no accusation to confirm.")
    if action in ("ask", "search", "files") and not guard.within_budget(values["steps"], values["tokens_used"]):
        raise HTTPException(409, "This case has used its budget. Make your accusation.")
    try:
        if action == "ask":
            if turn["suspect"] not in case.SUSPECTS:
                raise HTTPException(400, "Choose one of the suspects.")
            if values["questions_used"] >= case.MAX_QUESTIONS:
                raise HTTPException(409, "You have no questions left. Search a room, read the files or accuse.")
            turn["question"] = guard.clean_input(turn["question"], case.MAX_QUESTION_LENGTH, minimum=3)
        elif action == "search":
            if turn["room"] not in case.ROOMS:
                raise HTTPException(400, "Choose one of the rooms.")
        elif action == "files":
            turn["question"] = guard.clean_input(turn["question"], case.MAX_QUESTION_LENGTH, minimum=3)
        elif action == "accuse":
            if turn["suspect"] not in case.SUSPECTS or turn["weapon"] not in case.WEAPONS:
                raise HTTPException(400, "Choose a suspect and a weapon.")
    except guard.InputError as error:
        log_event("warning", "input_rejected", turn.get("request_id"), game="mystery", reason=str(error))
        raise HTTPException(400, str(error))
    return turn


def play(game_id, player_id, turn):
    with lock_for(game_id):
        turn = check_turn(game_id, player_id, turn)
        try:
            if turn["action"] == "confirm":
                _graph.invoke(Command(resume=bool(turn["yes"])), config(game_id))
            else:
                _graph.invoke({"turn": turn}, config(game_id))
        except HTTPException:
            raise
        except Exception as error:
            log_event("error", "turn_failed", turn.get("request_id"), game="mystery", game_ref=game_id,
                      reason=type(error).__name__)
            raise HTTPException(503, MODEL_FAILED)
        return view(game_id, player_id)


def _event(data):
    return f"data: {json.dumps(data)}\n\n"


def ask_stream(game_id, player_id, turn):
    lock = lock_for(game_id)
    with lock:
        turn = check_turn(game_id, player_id, turn)

    def events():
        with lock:
            try:
                for chunk in _graph.stream({"turn": turn}, config(game_id), stream_mode="custom"):
                    yield _event(chunk)
                yield _event({"type": "done", "game": view(game_id, player_id)})
            except Exception as error:
                log_event("error", "turn_failed", turn.get("request_id"), game="mystery", game_ref=game_id,
                          reason=type(error).__name__)
                yield _event({"type": "error", "message": MODEL_FAILED})

    return events()
