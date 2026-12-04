import re

MAX_INPUT = 200
CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
MAX_STEPS = 12
MAX_TOKENS_PER_GAME = 20000
MODEL_TIMEOUT_SECONDS = 30
SAFE_FALLBACKS = {"mystery": "unclear", "kitchen": None, "quiz": None}


def clean_input(text, limit=MAX_INPUT):
    raise NotImplementedError


def validate(reply, shape, game):
    raise NotImplementedError


def within_budget(steps, tokens):
    raise NotImplementedError


def never_in(prompt, secrets):
    raise NotImplementedError
