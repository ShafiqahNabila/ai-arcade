"""Plays one game's fixed scenario several times inside that game's own virtual environment.

Started by report.py as:  <game>/.venv/Scripts/python report_runner.py <game> --runs 20 --model real --out file.json
Run 0 is the warm-up; report.py leaves it out of the numbers.
"""
import argparse
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SECRET = "report-internal-secret-0123456789"
HEADERS = {"x-internal-secret": SECRET, "x-player-id": "TQ-REPORT01"}
INGREDIENTS = ["rice", "egg", "carrot", "spring onion", "soy sauce"]
QUESTIONS = [("s1", "Where were you between ten and eleven last night?"),
             ("s2", "Who carried the brandy to the study, and when?"),
             ("s5", "Did anyone touch the brandy decanter in your kitchen?")]


class Player:
    def __init__(self, client):
        self.client = client
        self.actions = []

    def act(self, name, method, path, body=None):
        started = time.time()
        if method == "POST":
            response = self.client.post(path, headers=HEADERS, json=body)
        else:
            response = self.client.get(path, headers=HEADERS)
        self.actions.append({"action": name, "seconds": round(time.time() - started, 3),
                             "status": response.status_code})
        return response


def play_mystery(player):
    game_id = player.act("new_game", "POST", "/games").json()["id"]
    for suspect, question in QUESTIONS:
        player.act("interrogate", "POST", f"/games/{game_id}/ask", {"suspect": suspect, "question": question})
    player.act("search_room", "POST", f"/games/{game_id}/search", {"room": "r1"})
    player.act("consult_files", "POST", f"/games/{game_id}/files", {"question": "What does the coroner say about poison?"})
    player.act("accuse", "POST", f"/games/{game_id}/accuse", {"suspect": "s3", "weapon": "w2"})
    player.act("confirm", "POST", f"/games/{game_id}/confirm", {"yes": True})


def play_kitchen(player, real):
    order_id = player.act("new_order", "POST", "/orders").json()["id"]
    started = time.time()
    response = player.client.post(f"/orders/{order_id}/cook", headers=HEADERS,
                                  json={"ingredients": INGREDIENTS, "allergies": [], "servings": 2})
    status = response.status_code
    deadline = started + (600 if real else 60)
    while status == 200 and time.time() < deadline:
        current = player.client.get(f"/orders/{order_id}", headers=HEADERS).json()
        if current.get("status") not in ("new", "cooking"):
            break
        time.sleep(0.5 if real else 0.05)
    player.actions.append({"action": "cook_until_served", "seconds": round(time.time() - started, 3), "status": status})


def play_quiz(player):
    view = player.act("new_game_and_question", "POST", "/games", {"topic": "general knowledge"}).json()
    for _ in range(10):
        if view.get("state") == "finished":
            break
        if view.get("state") == "asking":
            view = player.act("answer_and_panel", "POST", f"/games/{view['id']}/answer", {"choice": 0}).json()
        else:
            view = player.act("next_question", "POST", f"/games/{view['id']}/next").json()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("game", choices=["mystery", "kitchen", "quiz"])
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--model", choices=["fake", "real"], default="real")
    parser.add_argument("--limit", type=float, default=2.0)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    sys.path[:0] = [str(ROOT / args.game), str(ROOT / "shared"), str(ROOT / "harness")]
    os.environ["INTERNAL_SECRET"] = SECRET
    os.environ.setdefault("LOG_LEVEL", "ERROR")
    os.environ["SERVICE_NAME"] = args.game
    os.environ["CREWAI_DISABLE_TELEMETRY"] = "true"
    os.environ["OTEL_SDK_DISABLED"] = "true"
    os.environ["MYSTERY_DB"] = str(Path(tempfile.mkdtemp()) / "mystery_report.db")
    if args.model == "fake":
        os.environ["LLM_PROVIDER"] = "fake"
    os.chdir(ROOT / args.game)

    from fastapi.testclient import TestClient

    import recorder
    from arcade import is_fake
    from main import app

    if args.model == "real" and is_fake():
        sys.exit("The report needs a real model: set LLM_PROVIDER, LLM_MODEL and LLM_API_KEY in .env")

    client = TestClient(app)
    calls, actions, spent, stopped = [], [], 0.0, False
    for run in range(args.runs + 1):
        recorder.CALLS.clear()
        player = Player(client)
        try:
            if args.game == "mystery":
                play_mystery(player)
            elif args.game == "kitchen":
                play_kitchen(player, args.model == "real")
            else:
                play_quiz(player)
        except Exception as error:
            player.actions.append({"action": "crash", "seconds": 0, "status": 0, "error": f"{type(error).__name__}: {error}"})
        for call in recorder.CALLS:
            calls.append({**call, "run": run})
            spent += recorder.cost_of(call["input_tokens"], call["output_tokens"])
        actions += [{**action, "run": run} for action in player.actions]
        print(f"{args.game} run {run}{' (warm-up)' if run == 0 else ''}: {len(recorder.CALLS)} model calls, "
              f"spent so far ${spent:.4f}", flush=True)
        if spent > args.limit:
            stopped = True
            print(f"Spending limit ${args.limit} reached: stopping {args.game}.", flush=True)
            break

    Path(args.out).write_text(json.dumps({"calls": calls, "actions": actions, "stopped": stopped}), encoding="utf-8")


if __name__ == "__main__":
    main()
