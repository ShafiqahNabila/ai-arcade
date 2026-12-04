import random
import re

ROUNDS = 5
ANSWER_SECONDS = 30
GRACE_SECONDS = 2
POINTS = 10
QUESTION_TRIES = 3
TOPIC_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 &'\-]{1,39}")


class BadMove(ValueError):
    pass


def clean_topic(topic):
    raise NotImplementedError


def shuffled(question):
    raise NotImplementedError


def in_time(asked_at, now):
    raise NotImplementedError


def score(scores, correct, choices):
    raise NotImplementedError
