import random
import re

from models import Question

ROUNDS = 5
ANSWER_SECONDS = 30
GRACE_SECONDS = 2
POINTS = 10
QUESTION_TRIES = 3
TOPIC_PATTERN = re.compile(r"[A-Za-z0-9][A-Za-z0-9 &'\-]{1,39}")
DEFAULT_TOPIC = "general knowledge"


class BadMove(ValueError):
    pass


def clean_topic(topic):
    text = " ".join(str(topic or DEFAULT_TOPIC).split())
    if not TOPIC_PATTERN.fullmatch(text):
        raise BadMove("Topics are 2 to 40 letters, numbers, spaces, &, ' or -.")
    return text


def shuffled(question, rng=random):
    order = list(range(4))
    rng.shuffle(order)
    return Question(question=question.question,
                    options=[question.options[i] for i in order],
                    correct=order.index(question.correct))


def in_time(asked_at, now):
    return 0 <= now - asked_at <= ANSWER_SECONDS + GRACE_SECONDS


def score(scores, correct, choices):
    board = dict(scores)
    for who, choice in choices.items():
        board.setdefault(who, 0)
        if choice is not None and choice == correct:
            board[who] += POINTS
    return board


def sound_question(question):
    options = [option.strip().lower() for option in question.options]
    return bool(question.question.strip()) and all(options) and len(set(options)) == 4
