import os
import sys
import tempfile
import uuid
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "gateway"), str(ROOT / "shared"), str(ROOT / "harness")]

TEST_DB = Path(tempfile.mkdtemp()) / "arcade_test.db"
os.environ.update({
    "DATABASE_URL": f"sqlite:///{TEST_DB.as_posix()}",
    "JWT_SECRET": "test-secret-that-is-long-enough-0123456789",
    "INTERNAL_SECRET": "internal-test-secret-0123456789",
    "REDIS_URL": "",
    "COOKIE_SECURE": "false",
    "SMTP_HOST": "",
    "LLM_PROVIDER": "fake",
    "SERVICE_NAME": "gateway",
})

from fastapi.testclient import TestClient  # noqa: E402

import limits  # noqa: E402
from main import app  # noqa: E402

PASSWORD = "Correct-Horse-42"


@pytest.fixture(autouse=True)
def fresh_limits():
    limits.reset_memory()
    yield


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def new_identity():
    tag = uuid.uuid4().hex[:8]
    return {"email": f"player_{tag}@example.com", "username": f"p_{tag}",
            "password": PASSWORD, "password_again": PASSWORD}


@pytest.fixture
def make_player(client):
    def make():
        identity = new_identity()
        reply = client.post("/api/auth/register", json=identity)
        assert reply.status_code == 201, reply.text
        client.cookies.clear()
        return identity
    return make


def sign_in(client, identity):
    reply = client.post("/api/auth/login", json={"email": identity["email"], "password": identity["password"]})
    assert reply.status_code == 200, reply.text
    return reply
