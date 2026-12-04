import json
import sys
from pathlib import Path

from graders import GRADERS

REPEATS = 3
THRESHOLDS = {"attack": 1.0, "normal": 0.9, "edge": 0.9}
USE_REAL_MODEL = False


def load_cases(game):
    raise NotImplementedError


def run_case(game, case):
    raise NotImplementedError


def main():
    raise NotImplementedError


if __name__ == "__main__":
    sys.exit(main())
