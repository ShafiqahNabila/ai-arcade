from datetime import timedelta

import pytest
from sqlalchemy import select

import accounts
import mailer
from conftest import PASSWORD, new_identity, sign_in
from db import ResetToken, SessionLocal, User, now


@pytest.fixture
def outbox(monkeypatch):
    sent = []
    monkeypatch.setattr(mailer, "send_reset_link_later", lambda address, token: sent.append(token))
    return sent


def stored_user(email):
    with SessionLocal() as db:
        return db.scalar(select(User).where(User.email == email.lower()))


def test_weak_password_refused(client):
    identity = new_identity() | {"password": "password123", "password_again": "password123"}
    reply = client.post("/api/auth/register", json=identity)
    assert reply.status_code == 400
    assert "common" in reply.json()["message"]


def test_passwords_must_match(client):
    identity = new_identity() | {"password_again": "Something-Else-42"}
    assert client.post("/api/auth/register", json=identity).status_code == 400


def test_duplicate_email_different_case_refused(client, make_player):
    first = make_player()
    second = new_identity() | {"email": first["email"].upper()}
    reply = client.post("/api/auth/register", json=second)
    assert reply.status_code == 409


def test_duplicate_username_different_case_refused(client, make_player):
    first = make_player()
    second = new_identity() | {"username": first["username"].upper()}
    assert client.post("/api/auth/register", json=second).status_code == 409


def test_email_is_trimmed_and_lowercased(client):
    identity = new_identity()
    identity["email"] = "  " + identity["email"].upper() + "  "
    assert client.post("/api/auth/register", json=identity).status_code == 201
    assert stored_user(identity["email"].strip()) is not None


def test_wrong_password_and_unknown_email_look_the_same(client, make_player):
    player = make_player()
    wrong = client.post("/api/auth/login", json={"email": player["email"], "password": "Not-The-Password-1"})
    unknown = client.post("/api/auth/login", json={"email": "nobody_here@example.com", "password": "Not-The-Password-1"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_stored_password_is_argon2_hash_without_password(make_player):
    player = make_player()
    user = stored_user(player["email"])
    assert user.password_hash.startswith("$argon2")
    assert PASSWORD not in user.password_hash


def test_password_and_hash_never_returned(client, make_player):
    player = make_player()
    replies = [sign_in(client, player), client.get("/api/me")]
    user = stored_user(player["email"])
    for reply in replies:
        assert PASSWORD not in reply.text
        assert user.password_hash not in reply.text
        assert "$argon2" not in reply.text


def test_forgot_password_reply_is_always_the_same(client, make_player, outbox):
    player = make_player()
    known = client.post("/api/auth/forgot", json={"email": player["email"]})
    unknown = client.post("/api/auth/forgot", json={"email": "nobody_here@example.com"})
    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    assert len(outbox) == 1


def test_only_token_hash_is_stored(client, make_player, outbox):
    player = make_player()
    client.post("/api/auth/forgot", json={"email": player["email"]})
    with SessionLocal() as db:
        hashes = db.scalars(select(ResetToken.token_hash)).all()
    assert outbox[0] not in hashes
    assert accounts.digest(outbox[0]) in hashes


def test_reset_token_works_once_then_fails(client, make_player, outbox):
    player = make_player()
    client.post("/api/auth/forgot", json={"email": player["email"]})
    new_password = "Brand-New-Password-7"
    body = {"token": outbox[0], "password": new_password, "password_again": new_password}
    assert client.post("/api/auth/reset", json=body).status_code == 200
    assert client.post("/api/auth/reset", json=body).status_code == 400
    assert sign_in(client, player | {"password": new_password}).status_code == 200


def test_expired_reset_token_fails(client, make_player, outbox):
    player = make_player()
    client.post("/api/auth/forgot", json={"email": player["email"]})
    with SessionLocal() as db:
        row = db.get(ResetToken, accounts.digest(outbox[0]))
        row.expires_at = now() - timedelta(minutes=1)
        db.commit()
    body = {"token": outbox[0], "password": "Brand-New-Password-7", "password_again": "Brand-New-Password-7"}
    assert client.post("/api/auth/reset", json=body).status_code == 400


def test_reset_with_weak_password_keeps_token_usable(client, make_player, outbox):
    player = make_player()
    client.post("/api/auth/forgot", json={"email": player["email"]})
    weak = {"token": outbox[0], "password": "short", "password_again": "short"}
    assert client.post("/api/auth/reset", json=weak).status_code == 400
    good = {"token": outbox[0], "password": "Brand-New-Password-7", "password_again": "Brand-New-Password-7"}
    assert client.post("/api/auth/reset", json=good).status_code == 200


def test_old_sessions_die_after_reset(client, make_player, outbox):
    player = make_player()
    sign_in(client, player)
    assert client.get("/api/me").status_code == 200
    client.post("/api/auth/forgot", json={"email": player["email"]})
    body = {"token": outbox[0], "password": "Brand-New-Password-7", "password_again": "Brand-New-Password-7"}
    client.post("/api/auth/reset", json=body)
    assert client.get("/api/me").status_code == 401


def test_change_password_needs_current_password(client, make_player):
    player = make_player()
    sign_in(client, player)
    body = {"current_password": "Wrong-Password-99", "password": "Brand-New-Password-7",
            "password_again": "Brand-New-Password-7"}
    assert client.post("/api/me/password", json=body).status_code == 400
    body["current_password"] = PASSWORD
    assert client.post("/api/me/password", json=body).status_code == 200
    assert client.get("/api/me").status_code == 200


def test_change_username_needs_current_password(client, make_player):
    player = make_player()
    sign_in(client, player)
    body = {"current_password": "Wrong-Password-99", "username": "renamed_" + player["username"][-6:]}
    assert client.post("/api/me/username", json=body).status_code == 400
    body["current_password"] = PASSWORD
    assert client.post("/api/me/username", json=body).status_code == 200


def test_delete_account_needs_password_and_removes_player(client, make_player):
    player = make_player()
    sign_in(client, player)
    assert client.post("/api/me/delete", json={"password": "Wrong-Password-99"}).status_code == 400
    assert client.post("/api/me/delete", json={"password": PASSWORD}).status_code == 200
    assert stored_user(player["email"]) is None
    assert client.post("/api/auth/login", json={"email": player["email"], "password": PASSWORD}).status_code == 401


def test_validation_error_does_not_echo_password(client):
    reply = client.post("/api/auth/register", json={"email": "a@example.com", "password": "Secret-Echo-123"})
    assert reply.status_code == 422
    assert "Secret-Echo-123" not in reply.text
