import uuid

import case

OWNERS = {}


def new_game(player_id):
    raise NotImplementedError


def check_turn(game_id, player_id, turn):
    raise NotImplementedError


def play(game_id, player_id, turn):
    raise NotImplementedError


def view(game_id, player_id):
    raise NotImplementedError
