import os
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "quiz"), str(ROOT / "shared"), str(ROOT / "harness")]
os.environ.update({
    "LLM_PROVIDER": "fake",
    "INTERNAL_SECRET": "internal-test-secret-0123456789",
    "SERVICE_NAME": "quiz",
})

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

HEADERS = {"x-internal-secret": "internal-test-secret-0123456789", "x-player-id": "TQ-QUIZ0001"}


@pytest.fixture
def client():
    return TestClient(app)
