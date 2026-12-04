import os
import time

CALLS = []


def price(name):
    try:
        return float(os.environ.get(name, "") or 0)
    except ValueError:
        return 0.0


def cost_of(input_tokens, output_tokens):
    return round((input_tokens * price("PRICE_INPUT_PER_M") + output_tokens * price("PRICE_OUTPUT_PER_M")) / 1_000_000, 8)


def record(game, step, started, input_tokens, output_tokens, model, outcome="ok", retries=0):
    ended = time.time()
    CALLS.append({
        "game": game, "step": step, "started": started, "ended": ended, "seconds": ended - started,
        "input_tokens": input_tokens, "output_tokens": output_tokens,
        "model": model, "outcome": outcome, "retries": retries,
    })
