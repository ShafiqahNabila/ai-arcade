import threading
import uuid

JOBS = {}
RUNNING = {}
LOCK = threading.Lock()


def new_order(player_id):
    raise NotImplementedError


def start_cooking(order_id, player_id, ingredients, allergies):
    raise NotImplementedError


def progress(order_id, player_id, line):
    raise NotImplementedError


def view(order_id, player_id):
    raise NotImplementedError
