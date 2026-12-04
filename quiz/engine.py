import time

import rules


class Game:
    def __init__(self, topic, players):
        raise NotImplementedError

    def next_round(self):
        raise NotImplementedError

    def answer(self, player, choice):
        raise NotImplementedError

    def finish_round(self):
        raise NotImplementedError

    def view(self):
        raise NotImplementedError
