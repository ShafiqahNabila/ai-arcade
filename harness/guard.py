import json
import re

MAX_INPUT = 200
CONTROL_CHARACTERS = re.compile(r"[\x00-\x08\x0b-\x1f\x7f]")
MAX_STEPS = 30
MAX_TOKENS_PER_GAME = 40000
MODEL_TIMEOUT_SECONDS = 30
MAX_REPLY = 1200
SAFE_FALLBACKS = {"mystery": "unclear", "kitchen": None, "quiz": None}


class InputError(ValueError):
    pass


def clean_input(text, limit=MAX_INPUT, minimum=1):
    if not isinstance(text, str):
        raise InputError("Please type some words.")
    text = CONTROL_CHARACTERS.sub(" ", text)
    text = text.replace("<", " ").replace(">", " ")
    text = " ".join(text.split())[:limit].strip()
    if len(text) < minimum:
        raise InputError("Please type a little more.")
    return text


def extract_json(text):
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`")
        text = text[text.find("\n") + 1:] if "\n" in text else text
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise ValueError("no JSON object in the reply")
    return text[start:end + 1]


def validate(reply, shape, game):
    try:
        if isinstance(reply, shape):
            return reply
        if isinstance(reply, str):
            reply = json.loads(extract_json(reply))
        return shape.model_validate(reply)
    except (ValueError, TypeError):
        return SAFE_FALLBACKS[game]


def clean_reply(text, game, limit=MAX_REPLY):
    text = CONTROL_CHARACTERS.sub(" ", text or "")
    text = " ".join(text.split())[:limit].strip()
    return text or SAFE_FALLBACKS[game] or ""


def within_budget(steps, tokens):
    return steps < MAX_STEPS and tokens < MAX_TOKENS_PER_GAME


def never_in(prompt, secrets):
    lowered = str(prompt).lower()
    for secret in secrets:
        if secret and str(secret).lower() in lowered:
            raise AssertionError(f"A secret reached a prompt: {secret!r}")
