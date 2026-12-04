import csv
import statistics
import sys
import time
from pathlib import Path

from recorder import CALLS

RUNS_PER_GAME = 20
WARMUP_RUNS = 1
SPENDING_LIMIT_USD = 5.0
PRICE_INPUT_PER_M = 0.0
PRICE_OUTPUT_PER_M = 0.0
SCENARIOS = {
    "mystery": ["YOUR_SCRIPTED_ACTIONS"],
    "kitchen": ["YOUR_STANDARD_INGREDIENT_LIST"],
    "quiz": ["YOUR_FIVE_ROUNDS"],
}
CSV_COLUMNS = ["game", "run", "step", "started_at", "ended_at", "latency_s", "input_tokens",
               "output_tokens", "cost_usd", "outcome", "retries", "model"]


def percentile(values, share):
    raise NotImplementedError


def cost(call):
    raise NotImplementedError


def play_one(game, scenario):
    raise NotImplementedError


def summarise(game, calls):
    raise NotImplementedError


def write_report(rows):
    raise NotImplementedError


def main():
    raise NotImplementedError


if __name__ == "__main__":
    main()
