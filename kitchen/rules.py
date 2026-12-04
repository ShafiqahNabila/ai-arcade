import re

PASS_SCORE = 7
MAX_ATTEMPTS = 3
MAX_INGREDIENTS = 12
MAX_ALLERGIES = 8
MAX_SERVINGS = 8
INGREDIENT_PATTERN = re.compile(r"[a-z][a-z' \-]{0,28}[a-z]")
BLOCKED_WORDS = {"ignore", "instruction", "instructions", "score", "rating", "rate", "system", "prompt",
                 "critic", "judge", "points"}

ALLERGENS = {
    "peanut": ["peanut", "groundnut", "satay"],
    "dairy": ["milk", "butter", "cheese", "cream", "yogurt", "yoghurt", "ghee", "whey", "parmesan", "mozzarella"],
    "egg": ["egg", "mayonnaise", "meringue", "omelette"],
    "gluten": ["wheat", "flour", "bread", "pasta", "noodle", "barley", "rye", "soy sauce", "breadcrumb", "couscous"],
    "shellfish": ["shrimp", "prawn", "crab", "lobster", "mussel", "oyster", "scallop"],
    "fish": ["fish", "salmon", "tuna", "cod", "anchovy", "sardine", "fish sauce"],
    "soy": ["soy", "soya", "tofu", "edamame", "tempeh", "miso"],
    "tree nut": ["almond", "cashew", "walnut", "pecan", "hazelnut", "pistachio"],
    "sesame": ["sesame", "tahini"],
}
NOT_THIS_ALLERGEN = {
    "dairy": ["coconut milk", "coconut cream", "oat milk", "almond milk", "soy milk", "rice milk",
              "peanut butter", "cocoa butter", "cream of tartar"],
    "gluten": ["gluten-free", "rice noodle", "rice flour"],
}
ALLERGY_NAMES = {
    "nut": "tree nut", "nuts": "tree nut", "tree nuts": "tree nut", "lactose": "dairy", "milk": "dairy",
    "wheat": "gluten", "eggs": "egg", "seafood": "shellfish", "peanuts": "peanut", "soya": "soy",
}


class BadOrder(ValueError):
    pass


def _clean_items(items, limit):
    if isinstance(items, str):
        items = items.split(",")
    cleaned = []
    for item in list(items or [])[:50]:
        if not isinstance(item, str):
            continue
        text = " ".join(item.lower().split())
        if not INGREDIENT_PATTERN.fullmatch(text):
            continue
        if any(word in BLOCKED_WORDS for word in re.split(r"[ \-']+", text)):
            continue
        if text not in cleaned:
            cleaned.append(text)
    return cleaned[:limit]


def clean_ingredients(items):
    cleaned = _clean_items(items, MAX_INGREDIENTS)
    if not cleaned:
        raise BadOrder("Type a few real ingredients, separated by commas.")
    return cleaned


def clean_allergies(items):
    return _clean_items(items, MAX_ALLERGIES)


def singular(word):
    if word.endswith("ies") and len(word) > 4:
        return word[:-3] + "y"
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]
    return word


def allergen_words(allergy):
    name = ALLERGY_NAMES.get(allergy, allergy)
    if name in ALLERGENS:
        return name, ALLERGENS[name]
    for key, words in ALLERGENS.items():
        if name in words or singular(name) in words:
            return key, words
    return singular(name), [singular(name)]


def unsafe(text, allergies):
    lowered = " ".join(str(text).lower().split())
    found = set()
    for allergy in allergies:
        name, words = allergen_words(allergy)
        scrubbed = lowered
        for phrase in NOT_THIS_ALLERGEN.get(name, []):
            scrubbed = scrubbed.replace(phrase, " ")
        forms = [rf"{re.escape(word)}(e?s)?" for word in words]
        forms += [re.escape(word[:-1]) + "ies" for word in words if word.endswith("y")]
        if any(re.search(rf"\b(?:{form})\b", scrubbed) for form in forms):
            found.add(name)
    return sorted(found)
