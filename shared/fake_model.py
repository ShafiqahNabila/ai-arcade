FAKE_ANSWERS = {
    "mystery": {
        "interrogate": "I was in my own room most of the evening, Detective. I heard raised voices near the study before eleven, nothing more.",
        "search_room": "Dust hangs in the lamplight as you search every corner of the room.",
        "consult_files": "According to the files, the passage above is all the police recorded on that point.",
        "default": "I have nothing more to say.",
    },
    "kitchen": {
        "critic": '{"score": 8, "comment": "Bright, balanced and well seasoned.", "improvement": "Add something crunchy on top."}',
        "nutrition": '{"calories_per_serving": 480, "tip": "Add a handful of greens for fibre."}',
        "default": "{}",
    },
    "quiz": {
        "host": '{"line": "Contestants, fingers on buzzers!"}',
        "default": "{}",
    },
}

FAKE_FOOD = {
    "rice", "egg", "eggs", "carrot", "carrots", "onion", "onions", "spring", "garlic", "chicken", "beef", "pork",
    "tofu", "soy", "sauce", "noodles", "pasta", "bread", "cheese", "milk", "butter", "tomato", "tomatoes", "potato",
    "potatoes", "spinach", "pepper", "peppers", "mushroom", "mushrooms", "peanut", "peanuts", "sesame", "oil",
    "salt", "sugar", "flour", "beans", "lentils", "corn", "peas", "broccoli", "cabbage", "lemon", "lime", "apple",
    "banana", "yogurt", "cream", "shrimp", "prawn", "fish", "salmon", "tuna", "ginger", "chilli", "chili",
    "coconut", "eggplant", "zucchini", "cucumber", "lettuce", "ham", "bacon", "sausage", "oats", "honey",
}

FAKE_QUESTIONS = [
    {"question": "Which planet is known as the Red Planet?", "options": ["Mars", "Venus", "Jupiter", "Mercury"], "correct": 0},
    {"question": "What is the largest ocean on Earth?", "options": ["Pacific", "Atlantic", "Indian", "Arctic"], "correct": 0},
    {"question": "How many sides does a hexagon have?", "options": ["6", "5", "7", "8"], "correct": 0},
    {"question": "Which gas do plants take in for photosynthesis?", "options": ["Carbon dioxide", "Oxygen", "Nitrogen", "Helium"], "correct": 0},
    {"question": "Who wrote Romeo and Juliet?", "options": ["William Shakespeare", "Charles Dickens", "Jane Austen", "Mark Twain"], "correct": 0},
    {"question": "At sea level, water boils at how many degrees Celsius?", "options": ["100", "90", "80", "120"], "correct": 0},
]


def fake_reply(game, step="default"):
    answers = FAKE_ANSWERS[game]
    return answers.get(step, answers["default"])


def fake_pantry(items):
    usable = [item for item in items if any(word in FAKE_FOOD for word in item.split())]
    return {"usable": usable, "rejected": [item for item in items if item not in usable]}


def fake_recipe(items):
    return {
        "title": f"Leftover {items[0]} skillet",
        "ingredients": [f"1 cup {item}" for item in items] + ["1 pinch salt"],
        "steps": ["Chop everything into bite-sized pieces.", "Fry in a hot pan for 8 minutes.", "Season and serve."],
    }


def fake_question(round_number):
    return FAKE_QUESTIONS[round_number % len(FAKE_QUESTIONS)]


def fake_belief(question_text, options):
    for item in FAKE_QUESTIONS:
        if item["question"] == question_text:
            truth = item["options"][item["correct"]]
            return options.index(truth) if truth in options else 0
    return 0
