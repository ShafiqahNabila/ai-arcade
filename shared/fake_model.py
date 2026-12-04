FAKE_ANSWERS = {
    "mystery": "YOUR_SUSPECT_ANSWER",
    "kitchen": "YOUR_RECIPE_JSON",
    "quiz": "YOUR_ANSWER_JSON",
}


def fake_reply(game):
    return FAKE_ANSWERS[game]
