import json
import re
import time
from contextlib import asynccontextmanager
from ipaddress import ip_address, ip_network

import httpx
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

import accounts
import config
import limits
import mailer
import proxy
import results
import security
from accounts import AccountError
from arcade import setting
from db import SessionLocal, init_db
from logs import log_event, new_request_id

TRUSTED_PROXIES = [ip_network(part.strip(), strict=False)
                   for part in setting("TRUSTED_PROXIES", "127.0.0.1/32,::1/128").split(",") if part.strip()]
CODES = {400: "bad_request", 401: "signed_out", 403: "forbidden", 404: "not_found", 405: "not_allowed",
         409: "conflict", 413: "too_large", 422: "bad_request", 429: "rate_limited", 500: "server_error",
         502: "game_error", 503: "game_down", 504: "game_slow"}
REF_PATTERN = re.compile(r"[A-Za-z0-9_\-]{1,36}")


@asynccontextmanager
async def lifespan(_app):
    init_db()
    if not limits.SHARED:
        log_event("warning", "memory_rate_limits", None,
                  note="REDIS_URL not set: rate-limit counters are in memory, correct for one process only")
    yield


app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def current(request: Request, db=Depends(get_db)):
    return security.current_player(request, db)


def client_ip(request: Request):
    peer = request.client.host if request.client else "unknown"
    try:
        peer_ip = ip_address(peer)
    except ValueError:
        return peer
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded and any(peer_ip in network for network in TRUSTED_PROXIES):
        candidate = forwarded.split(",")[-1].strip()
        try:
            return str(ip_address(candidate))
        except ValueError:
            return peer
    return peer


def rid(request: Request):
    return getattr(request.state, "request_id", None)


def error(status, message, headers=None):
    return JSONResponse({"message": message, "code": CODES.get(status, "error")}, status_code=status,
                        headers=headers)


@app.exception_handler(AccountError)
async def account_error(_request, exc: AccountError):
    return error(exc.status, exc.message)


@app.exception_handler(StarletteHTTPException)
async def http_error(_request, exc: StarletteHTTPException):
    message = exc.detail if isinstance(exc.detail, str) else "That request was refused."
    return error(exc.status_code, message, getattr(exc, "headers", None))


@app.exception_handler(RequestValidationError)
async def validation_error(_request, exc: RequestValidationError):
    fields = sorted({str(item["loc"][-1]) for item in exc.errors() if item.get("loc")})
    return error(422, "Some fields are missing or wrong: " + ", ".join(fields))


@app.exception_handler(Exception)
async def unexpected_error(request: Request, exc: Exception):
    log_event("error", "unhandled", rid(request), reason=type(exc).__name__, path=request.url.path)
    return error(500, "Something went wrong on our side. Please try again.")


@app.middleware("http")
async def every_request(request: Request, call_next):
    request.state.request_id = new_request_id()
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception as exc:
        log_event("error", "unhandled", request.state.request_id, reason=type(exc).__name__,
                  path=request.url.path)
        response = error(500, "Something went wrong on our side. Please try again.")
    response.headers["x-request-id"] = request.state.request_id
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    level = "warning" if response.status_code in (401, 403, 429) else "info"
    log_event(level, "request", request.state.request_id, method=request.method, path=request.url.path,
              status=response.status_code, latency_ms=int((time.perf_counter() - started) * 1000))
    return response


class RegisterBody(BaseModel):
    email: str = Field(max_length=320)
    username: str = Field(max_length=64)
    password: str = Field(max_length=1024)
    password_again: str = Field(max_length=1024)


class LoginBody(BaseModel):
    email: str = Field(max_length=320)
    password: str = Field(max_length=1024)


class ForgotBody(BaseModel):
    email: str = Field(max_length=320)


class ResetBody(BaseModel):
    token: str = Field(max_length=200)
    password: str = Field(max_length=1024)
    password_again: str = Field(max_length=1024)


class PasswordBody(BaseModel):
    current_password: str = Field(max_length=1024)
    password: str = Field(max_length=1024)
    password_again: str = Field(max_length=1024)


class UsernameBody(BaseModel):
    current_password: str = Field(max_length=1024)
    username: str = Field(max_length=64)


class DeleteBody(BaseModel):
    password: str = Field(max_length=1024)


def public_player(user):
    return {"username": user.username, "game_id": user.game_id}


@app.get("/api/health")
async def health():
    games = {}
    async with httpx.AsyncClient(timeout=2) as client:
        for game, base in proxy.SERVICES.items():
            try:
                games[game] = (await client.get(f"{base}/health")).status_code == 200
            except httpx.HTTPError:
                games[game] = False
    return {"ok": True, "games": games, "password_reset": mailer.mail_enabled()}


@app.post("/api/auth/register", status_code=201)
def register(body: RegisterBody, request: Request, response: Response, db=Depends(get_db)):
    limits.take("register", client_ip(request))
    user = accounts.register(db, body.email, body.username, body.password, body.password_again)
    security.start_session(response, db, user)
    log_event("info", "account_created", rid(request), player=user.game_id)
    return public_player(user)


@app.post("/api/auth/login")
def login(body: LoginBody, request: Request, response: Response, db=Depends(get_db)):
    key = f"{client_ip(request)}|{body.email.strip().lower()}"
    limits.check("login", key)
    try:
        user = accounts.login(db, body.email, body.password)
    except AccountError:
        limits.hit("login", key)
        log_event("warning", "login_failed", rid(request), ip=client_ip(request))
        raise
    security.start_session(response, db, user)
    log_event("info", "login", rid(request), player=user.game_id)
    return public_player(user)


@app.post("/api/auth/refresh")
def refresh(request: Request, response: Response, db=Depends(get_db)):
    user, new_refresh = security.rotate_refresh_token(db, request.cookies.get(config.REFRESH_COOKIE, ""))
    security.start_session(response, db, user, new_refresh)
    return public_player(user)


@app.post("/api/auth/logout")
def logout(request: Request, response: Response, db=Depends(get_db)):
    security.end_session(request, db)
    security.clear_session(response)
    return {"ok": True}


@app.post("/api/auth/logout-everywhere")
def logout_everywhere(response: Response, player=Depends(current), db=Depends(get_db)):
    security.revoke_player(db, player.id)
    security.clear_session(response)
    return {"ok": True}


@app.post("/api/auth/forgot")
def forgot(body: ForgotBody, request: Request, db=Depends(get_db)):
    limits.take("forgot", f"{client_ip(request)}|{body.email.strip().lower()}")
    accounts.request_reset(db, body.email)
    return {"message": "If that email has an account, a link is on its way."}


@app.post("/api/auth/reset")
def reset(body: ResetBody, request: Request, db=Depends(get_db)):
    limits.take("reset", client_ip(request))
    if body.password != body.password_again:
        raise AccountError("The two passwords do not match.")
    user = accounts.reset_password(db, body.token, body.password)
    log_event("info", "password_reset", rid(request), player=user.game_id)
    return {"message": "Your password is changed. Please sign in."}


@app.get("/api/me")
def me(player=Depends(current)):
    return {"username": player.username, "game_id": player.game_id, "email": player.email, "role": player.role}


@app.post("/api/me/password")
def change_password(body: PasswordBody, response: Response, player=Depends(current), db=Depends(get_db)):
    limits.take("sensitive", player.id)
    accounts.change_password(db, player, body.current_password, body.password, body.password_again)
    security.start_session(response, db, player)
    return {"message": "Password changed. Other devices are signed out."}


@app.post("/api/me/username")
def change_username(body: UsernameBody, player=Depends(current), db=Depends(get_db)):
    limits.take("sensitive", player.id)
    accounts.change_username(db, player, body.current_password, body.username)
    return public_player(player)


@app.post("/api/me/delete")
def delete_account(body: DeleteBody, response: Response, player=Depends(current), db=Depends(get_db)):
    limits.take("sensitive", player.id)
    accounts.delete_account(db, player, body.password)
    security.clear_session(response)
    return {"message": "Your account and all your results are deleted."}


def record_finished(db, player, game, finished, request_id):
    try:
        ref, outcome = str(finished["ref"]), str(finished["outcome"])
        points, effort = int(finished["points"]), int(finished["effort"])
    except (KeyError, TypeError, ValueError):
        log_event("warning", "bad_finished_block", request_id, game=game)
        return
    if not REF_PATTERN.fullmatch(ref) or len(outcome) > 10:
        log_event("warning", "bad_finished_block", request_id, game=game)
        return
    if results.record_result(db, player.id, game, f"{game}:{ref}", outcome, points, effort):
        log_event("info", "result_recorded", request_id, game=game, player=player.game_id, outcome=outcome)


@app.api_route("/api/games/{game}/{path:path}", methods=["GET", "POST"])
async def game_call(game: str, path: str, request: Request, player=Depends(current), db=Depends(get_db)):
    if game not in proxy.SERVICES or not proxy.allowed(game, path):
        raise HTTPException(404, "Not found.")
    body = None
    starts_game = request.method == "POST" and path == proxy.NEW_GAME_PATH[game]
    if request.method == "POST":
        limits.take("action", player.id)
        if starts_game:
            limits.check("new_game", player.id)
        limits.take_daily_model_action(player.id)
        raw = await request.body()
        if len(raw) > config.MAX_BODY_BYTES:
            raise HTTPException(413, "That request is too large.")
        try:
            body = json.loads(raw) if raw else {}
        except ValueError:
            raise HTTPException(400, "That request is not valid JSON.")
    else:
        limits.take("poll", player.id)
    reply = await proxy.forward(game, path, request.method, player, body, rid(request),
                                request.headers.get("accept", ""))
    if starts_game:
        limits.hit("new_game", player.id)
    if isinstance(reply, Response):
        return reply
    if isinstance(reply, dict) and isinstance(reply.get("finished"), dict):
        record_finished(db, player, game, reply["finished"], rid(request))
    return reply


@app.get("/api/leaderboard/{game}")
def leaderboard(game: str, player=Depends(current), db=Depends(get_db)):
    if game not in results.GAMES:
        raise HTTPException(404, "Not found.")
    limits.take("leaderboard", player.id)
    return results.board(db, game, player.id)
