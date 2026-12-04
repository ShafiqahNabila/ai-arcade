import os
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "kitchen"), str(ROOT / "shared"), str(ROOT / "harness")]
os.environ.update({
    "LLM_PROVIDER": "fake",
    "INTERNAL_SECRET": "internal-test-secret-0123456789",
    "SERVICE_NAME": "kitchen",
    "CREWAI_DISABLE_TELEMETRY": "true",
    "OTEL_SDK_DISABLED": "true",
})

from fastapi.testclient import TestClient  # noqa: E402

import jobs  # noqa: E402
from main import app  # noqa: E402

HEADERS = {"x-internal-secret": "internal-test-secret-0123456789", "x-player-id": "TQ-COOK0001"}
NORMAL = ["rice", "egg", "carrot", "spring onion", "soy sauce"]


@pytest.fixture(autouse=True)
def empty_kitchen():
    jobs.JOBS.clear()
    jobs.RUNNING.clear()
    yield


@pytest.fixture
def client():
    return TestClient(app)


def order(client, ingredients, allergies=(), headers=HEADERS, wait=True):
    created = client.post("/orders", headers=headers)
    assert created.status_code == 200, created.text
    order_id = created.json()["id"]
    started = client.post(f"/orders/{order_id}/cook", headers=headers,
                          json={"ingredients": list(ingredients), "allergies": list(allergies)})
    if not wait or started.status_code != 200:
        return started
    deadline = time.time() + 30
    while time.time() < deadline:
        reply = client.get(f"/orders/{order_id}", headers=headers)
        if reply.json()["status"] not in ("new", "cooking"):
            return reply
        time.sleep(0.05)
    raise AssertionError("the order never finished")
