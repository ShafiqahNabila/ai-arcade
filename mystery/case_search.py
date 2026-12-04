from pathlib import Path

CASE_FILES = Path(__file__).parent / "data" / "case_files"
TOP_K = 3
MIN_SCORE = 1


def load_passages():
    raise NotImplementedError


def search(question):
    raise NotImplementedError
