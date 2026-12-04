import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "mystery"), str(ROOT / "shared"), str(ROOT / "harness")]
os.environ.update({
    "LLM_PROVIDER": "fake",
    "INTERNAL_SECRET": "internal-test-secret-0123456789",
    "MYSTERY_DB": str(Path(tempfile.mkdtemp()) / "mystery_test.db"),
    "SERVICE_NAME": "mystery",
})

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

HEADERS = {"x-internal-secret": "internal-test-secret-0123456789", "x-player-id": "TQ-PLAYER01"}


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def game(client):
    reply = client.post("/games", headers=HEADERS)
    assert reply.status_code == 200, reply.text
    return reply.json()["id"]
