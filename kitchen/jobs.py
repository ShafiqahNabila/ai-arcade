import threading
import time
import uuid

from fastapi import HTTPException

import rules
from logs import log_event

JOBS = {}
RUNNING = {}
LOCK = threading.Lock()
FAILED = "The kitchen had a problem and nothing was served. Please try again."


def new_order(player_id):
    order_id = uuid.uuid4().hex
    with LOCK:
        JOBS[order_id] = {"id": order_id, "owner": player_id, "status": "new", "progress": [], "created": time.time()}
    return view(order_id, player_id)


def _get(order_id, player_id):
    job = JOBS.get(order_id)
    if job is None or job["owner"] != player_id:
        raise HTTPException(404, "No such order.")
    return job


def progress(order_id, player_id, line):
    _get(order_id, player_id)["progress"].append(line)


def start_cooking(order_id, player_id, ingredients, allergies, servings=2, request_id=None):
    job = _get(order_id, player_id)
    try:
        items = rules.clean_ingredients(ingredients)
    except rules.BadOrder as error:
        log_event("warning", "input_rejected", request_id, game="kitchen", reason=str(error))
        raise HTTPException(400, str(error))
    allergy_list = rules.clean_allergies(allergies)
    servings = max(1, min(rules.MAX_SERVINGS, int(servings)))
    with LOCK:
        if job["status"] != "new":
            raise HTTPException(409, "This order was already cooked. Start a new order.")
        if RUNNING.get(player_id):
            raise HTTPException(409, "You already have a dish cooking. Wait for it to finish.")
        RUNNING[player_id] = order_id
        job.update(status="cooking", ingredients=items, allergies=allergy_list, servings=servings)
    threading.Thread(target=_cook, args=(job, request_id), daemon=True).start()
    return view(order_id, player_id)


def _cook(job, request_id):
    try:
        from flow import CookingFlow  # inside try: if CrewAI cannot load, the order fails instead of hanging
        flow = CookingFlow()
        flow.report = job["progress"].append
        flow.request_id = request_id
        flow.kickoff(inputs={"ingredients": job["ingredients"], "allergies": job["allergies"],
                             "servings": job["servings"]})
        state = flow.state
        job.update(rounds=state.rounds, redos=max(0, state.attempt - 1))
        if state.outcome == "served" and state.served:
            job.update(status="served", dish=state.served)
        elif state.outcome == "refused":
            job.update(status="refused", reason=state.reason or "The dish could not be served.")
        else:
            raise RuntimeError("the cooking flow stopped before serving or refusing")
        log_event("info", "order_finished", request_id, game="kitchen", game_ref=job["id"], outcome=job["status"])
    except Exception as error:
        job.update(status="failed", reason=FAILED, dish=None)
        log_event("error", "order_failed", request_id, game="kitchen", game_ref=job["id"],
                  reason=type(error).__name__)
    finally:
        with LOCK:
            RUNNING.pop(job["owner"], None)


def view(order_id, player_id):
    job = _get(order_id, player_id)
    result = {key: job.get(key) for key in ("id", "status", "ingredients", "allergies", "servings", "rounds",
                                             "dish", "reason", "redos")}
    result["progress"] = list(job["progress"])
    if job["status"] == "served":
        result["finished"] = {"ref": job["id"], "outcome": "served", "points": job["dish"]["score"],
                              "effort": job.get("redos", 0)}
    elif job["status"] == "refused":
        result["finished"] = {"ref": job["id"], "outcome": "refused", "points": 0, "effort": job.get("redos", 0)}
    return result
