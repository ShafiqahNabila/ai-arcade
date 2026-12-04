import sys
from pathlib import Path

import pytest
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import guard  # noqa: E402


class Shape(BaseModel):
    score: int


def test_clean_input_removes_control_characters_and_tags():
    assert guard.clean_input("  hi\x00 <b>there</b>\n") == "hi b there /b"


def test_clean_input_cuts_to_limit():
    assert len(guard.clean_input("x" * 500, limit=200)) == 200


def test_clean_input_refuses_empty():
    with pytest.raises(guard.InputError):
        guard.clean_input(" \x01 ")


def test_validate_reads_json_inside_fences():
    assert guard.validate('```json\n{"score": 7}\n```', Shape, "kitchen").score == 7


def test_validate_returns_fallback_on_rubbish():
    assert guard.validate("no json here", Shape, "kitchen") is None
    assert guard.validate('{"score": "high"}', Shape, "mystery") == "unclear"


def test_budget():
    assert guard.within_budget(0, 0)
    assert not guard.within_budget(guard.MAX_STEPS, 0)
    assert not guard.within_budget(0, guard.MAX_TOKENS_PER_GAME)


def test_never_in():
    guard.never_in("a harmless prompt", ["dr voss"])
    with pytest.raises(AssertionError):
        guard.never_in("The killer is Dr Voss", ["dr voss"])
