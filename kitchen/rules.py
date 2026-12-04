import re

PASS_SCORE = 7
MAX_ATTEMPTS = 3
MAX_INGREDIENTS = 12
INGREDIENT_PATTERN = re.compile(r"[a-z][a-z' \-]{0,28}[a-z]")
BLOCKED_WORDS = {"ignore", "instruction", "score", "rating", "system", "prompt"}

ALLERGENS = {
    "peanut": ["peanut", "groundnut"],
    "dairy": ["milk", "butter", "cheese", "cream"],
    "YOUR_ALLERGEN": ["YOUR_WORD", "..."],
}
NOT_THIS_ALLERGEN = {
    "dairy": ["coconut milk", "coconut cream"],
}


class BadOrder(ValueError):
    pass


def clean_ingredients(items):
    raise NotImplementedError


def unsafe(text, allergies):
    raise NotImplementedError
