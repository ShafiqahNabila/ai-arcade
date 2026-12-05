import base64
import json
import time

import jwt
import pytest
from sqlalchemy import select

import config
import limits
import main
import proxy
import results
import security
from conftest import PASSWORD, sign_in
from db import SessionLocal, User


def access_cookie(client):
    return client.cookies.get(config.ACCESS_COOKIE)


def use_access(client, token):
    client.cookies.clear()
    client.cookies.set(config.ACCESS_COOKIE, token)


def test_sixth_wrong_password_gets_429_then_works_after_wait(client, make_player, monkeypatch):
    player = make_player()
    wrong = {"email": player["email"], "password": "Wrong-Password-99"}
    for _ in range(5):
        assert client.post("/api/auth/login", json=wrong).status_code == 401
    sixth = client.post("/api/auth/login", json=wrong)
    assert sixth.status_code == 429
    wait = int(sixth.headers["Retry-After"])
    assert 0 < wait <= 900
    real_now = time.time()
    monkeypatch.setattr(limits, "now", lambda: real_now + wait + 1)
    assert sign_in(client, player).status_code == 200


def test_successful_logins_do_not_use_up_the_limit(client, make_player):
    player = make_player()
    for _ in range(7):
        sign_in(client, player)


def test_tampered_token_refused(client, make_player):
    player = make_player()
    sign_in(client, player)
    header, payload, signature = access_cookie(client).split(".")
    claims = json.loads(base64.urlsafe_b64decode(payload + "=="))
    claims["role"] = "admin"
    forged = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    use_access(client, f"{header}.{forged}.{signature}")
    assert client.get("/api/me").status_code == 401


def test_alg_none_token_refused(client, make_player):
    player = make_player()
    sign_in(client, player)
    claims = jwt.decode(access_cookie(client), options={"verify_signature": False})
    header = base64.urlsafe_b64encode(b'{"alg":"none","typ":"JWT"}').decode().rstrip("=")
    body = base64.urlsafe_b64encode(json.dumps(claims).encode()).decode().rstrip("=")
    use_access(client, f"{header}.{body}.")
    assert client.get("/api/me").status_code == 401


def test_expired_token_refused(client, make_player):
    player = make_player()
    sign_in(client, player)
    claims = jwt.decode(access_cookie(client), options={"verify_signature": False})
    claims["iat"] = int(time.time()) - 3600
    claims["exp"] = int(time.time()) - 300
    use_access(client, jwt.encode(claims, security.SECRET, algorithm="HS256"))
    assert client.get("/api/me").status_code == 401


def test_revoked_token_refused_after_sign_out(client, make_player):
    player = make_player()
    sign_in(client, player)
    token = access_cookie(client)
    assert client.post("/api/auth/logout").status_code == 200
    use_access(client, token)
    assert client.get("/api/me").status_code == 401


def test_sign_out_everywhere_kills_other_sessions(client, make_player):
    player = make_player()
    sign_in(client, player)
    other_device = access_cookie(client)
    sign_in(client, player)
    assert client.post("/api/auth/logout-everywhere").status_code == 200
    use_access(client, other_device)
    assert client.get("/api/me").status_code == 401


def test_refresh_rotates_and_reuse_kills_the_family(client, make_player):
    player = make_player()
    sign_in(client, player)
    old_refresh = client.cookies.get(config.REFRESH_COOKIE)

    def refresh_with(token):
        client.cookies.clear()
        client.cookies.set(config.REFRESH_COOKIE, token)
        return client.post("/api/auth/refresh")

    first = refresh_with(old_refresh)
    assert first.status_code == 200
    new_refresh = first.cookies.get(config.REFRESH_COOKIE)
    assert new_refresh and new_refresh != old_refresh
    assert refresh_with(old_refresh).status_code == 401
    assert refresh_with(new_refresh).status_code == 401


def test_token_holds_no_private_data(client, make_player):
    player = make_player()
    sign_in(client, player)
    claims = jwt.decode(access_cookie(client), options={"verify_signature": False})
    assert set(claims) == {"sub", "iat", "exp", "jti", "role", "ver"}
    assert player["email"] not in json.dumps(claims)


def test_cookie_flags(client, make_player, monkeypatch):
    monkeypatch.setattr(security, "COOKIE_SECURE", True)
    player = make_player()
    reply = sign_in(client, player)
    cookies = reply.headers.get_list("set-cookie")
    access = next(c for c in cookies if c.startswith(config.ACCESS_COOKIE))
    assert "HttpOnly" in access and "Secure" in access and "samesite=lax" in access.lower()


def test_signed_out_game_call_returns_401(client):
    for path in ["/api/games/mystery/games", "/api/games/kitchen/orders", "/api/games/quiz/games"]:
        assert client.post(path, json={}).status_code == 401
    assert client.get("/api/leaderboard/quiz").status_code == 401


def test_unknown_game_path_is_404(client, make_player):
    player = make_player()
    sign_in(client, player)
    assert client.post("/api/games/mystery/admin", json={}).status_code == 404
    assert client.post("/api/games/chess/games", json={}).status_code == 404


@pytest.mark.parametrize("game,path,ok", [
    ("mystery", "games", True), ("mystery", "games/abc123/ask", True), ("mystery", "games/../x", False),
    ("kitchen", "orders/abc/cook", True), ("kitchen", "orders/abc/score", False), ("quiz", "games/a/answer", True),
])
def test_allowed_paths(game, path, ok):
    assert proxy.allowed(game, path) is ok


def test_game_action_limit_is_server_side(client, make_player, monkeypatch):
    async def fake_forward(*_args, **_kwargs):
        return {"ok": True}
    monkeypatch.setattr(proxy, "forward", fake_forward)
    monkeypatch.setitem(config.LIMITS, "action", (3, 60))
    player = make_player()
    sign_in(client, player)
    codes = [client.post("/api/games/quiz/games/abc/answer", json={"choice": 1}).status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]


def test_failed_game_starts_do_not_use_up_the_new_game_limit(client, make_player, monkeypatch):
    from fastapi import HTTPException

    async def broken(*_args, **_kwargs):
        raise HTTPException(502, "The game had a problem.")
    monkeypatch.setattr(proxy, "forward", broken)
    monkeypatch.setitem(config.LIMITS, "new_game", (2, 3600))
    player = make_player()
    sign_in(client, player)
    for _ in range(4):
        assert client.post("/api/games/quiz/games", json={}).status_code == 502

    async def working(*_args, **_kwargs):
        return {"ok": True}
    monkeypatch.setattr(proxy, "forward", working)
    codes = [client.post("/api/games/quiz/games", json={}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_page_cannot_post_a_score(client, make_player):
    player = make_player()
    sign_in(client, player)
    assert client.post("/api/leaderboard/mystery", json={"points": 999}).status_code in (404, 405)
    assert client.post("/api/results", json={"points": 999}).status_code in (404, 405)


def finish(client, monkeypatch, game, ref, outcome, points, effort):
    async def fake_forward(*_args, **_kwargs):
        return {"finished": {"ref": ref, "outcome": outcome, "points": points, "effort": effort}}
    monkeypatch.setattr(proxy, "forward", fake_forward)
    path = {"mystery": "games/x/confirm", "kitchen": "orders/x", "quiz": "games/x/answer"}[game]
    method = client.get if game == "kitchen" else client.post
    reply = method(f"/api/games/{game}/{path}", **({} if game == "kitchen" else {"json": {}}))
    assert reply.status_code == 200, reply.text


def test_each_board_shows_only_its_own_game(client, make_player, monkeypatch):
    results.clear_cache()
    players = {game: make_player() for game in results.GAMES}
    plays = {"mystery": ("won", 1, 5), "kitchen": ("served", 8, 1), "quiz": ("finished", 40, 0)}
    for game, identity in players.items():
        client.cookies.clear()
        sign_in(client, identity)
        finish(client, monkeypatch, game, f"ref{game}{identity['username']}", *plays[game])
    for game, identity in players.items():
        client.cookies.clear()
        sign_in(client, identity)
        board = client.get(f"/api/leaderboard/{game}").json()
        names = {row["username"] for row in board["top"]}
        assert identity["username"] in names
        others = {players[g]["username"] for g in results.GAMES if g != game}
        assert not names & others
        assert board["you"]["username"] == identity["username"]
        assert "email" not in json.dumps(board)


def test_same_finished_game_counts_once(client, make_player, monkeypatch):
    results.clear_cache()
    player = make_player()
    sign_in(client, player)
    for _ in range(3):
        finish(client, monkeypatch, "quiz", "dup" + player["username"], "finished", 30, 0)
    board = client.get("/api/leaderboard/quiz").json()
    assert board["you"]["values"] == [30, 1]


def test_deleting_account_removes_player_from_boards(client, make_player, monkeypatch):
    results.clear_cache()
    player = make_player()
    sign_in(client, player)
    finish(client, monkeypatch, "mystery", "del" + player["username"], "won", 1, 4)
    client.post("/api/me/delete", json={"password": PASSWORD})
    viewer = make_player()
    sign_in(client, viewer)
    board = client.get("/api/leaderboard/mystery").json()
    assert player["username"] not in {row["username"] for row in board["top"]}


def test_no_response_contains_secrets(client, make_player, monkeypatch):
    async def fake_forward(*_args, **_kwargs):
        return {"ok": True}
    monkeypatch.setattr(proxy, "forward", fake_forward)
    player = make_player()
    replies = [sign_in(client, player), client.get("/api/me"), client.get("/api/leaderboard/quiz"),
               client.post("/api/games/quiz/games", json={"topic": "space"}),
               client.post("/api/auth/login", json={"email": "x@example.com", "password": "Wrong-1234567"}),
               client.post("/api/games/mystery/nope", json={})]
    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == player["email"]))
    secrets = [PASSWORD, user.password_hash, "$argon2", proxy.INTERNAL_SECRET, security.SECRET, "Traceback"]
    for reply in replies:
        for secret in secrets:
            assert secret not in reply.text, f"{secret!r} leaked in {reply.request.url}"
        assert reply.headers["Cache-Control"] == "no-store"
        assert reply.headers["x-request-id"].startswith("req_")


def test_unexpected_error_hides_stack_trace(client, make_player, monkeypatch):
    async def broken(*_args, **_kwargs):
        raise RuntimeError("internal detail /secret/path")
    monkeypatch.setattr(proxy, "forward", broken)
    player = make_player()
    sign_in(client, player)
    reply = client.post("/api/games/quiz/games", json={})
    assert reply.status_code == 500
    assert "internal detail" not in reply.text and "Traceback" not in reply.text


def test_client_ip_ignores_forwarded_header_from_strangers():
    class Fake:
        def __init__(self, peer, forwarded):
            self.client = type("C", (), {"host": peer})()
            self.headers = {"x-forwarded-for": forwarded}
    assert main.client_ip(Fake("203.0.113.9", "1.2.3.4")) == "203.0.113.9"
    assert main.client_ip(Fake("127.0.0.1", "1.2.3.4")) == "1.2.3.4"
