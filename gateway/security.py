import hashlib
import secrets
import time
import uuid
from datetime import timedelta

import jwt
from fastapi import HTTPException
from sqlalchemy import delete, update

import config
import limits
from arcade import setting
from db import RefreshToken, User, aware, now

SECRET = setting("JWT_SECRET")
if len(SECRET.encode()) < 32:
    raise RuntimeError("JWT_SECRET must be at least 32 random bytes. Make one with: "
                       "python -c \"import secrets; print(secrets.token_urlsafe(48))\"")
COOKIE_SECURE = setting("COOKIE_SECURE", "true").lower() == "true"
SIGNED_OUT = "Please sign in again."


def _digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def make_access_token(user):
    issued = int(time.time())
    claims = {
        "sub": str(user.id),
        "iat": issued,
        "exp": issued + config.ACCESS_MINUTES * 60,
        "jti": uuid.uuid4().hex,
        "role": user.role,
        "ver": user.token_version,
    }
    return jwt.encode(claims, SECRET, algorithm=config.JWT_ALGORITHM)


def read_token(token):
    try:
        return jwt.decode(token, SECRET, algorithms=[config.JWT_ALGORITHM],
                          options={"require": ["exp", "iat", "sub", "jti"]})
    except jwt.InvalidTokenError:
        raise HTTPException(401, SIGNED_OUT)


def make_refresh_token(db, user, family=None):
    token = secrets.token_urlsafe(32)
    db.add(RefreshToken(token_hash=_digest(token), user_id=user.id, family=family or uuid.uuid4().hex,
                        expires_at=now() + timedelta(days=config.REFRESH_DAYS)))
    db.commit()
    return token


def rotate_refresh_token(db, token):
    row = db.get(RefreshToken, _digest(token or ""))
    if row is None:
        raise HTTPException(401, SIGNED_OUT)
    if row.used_at is not None:
        db.execute(update(RefreshToken).where(RefreshToken.family == row.family).values(used_at=now()))
        db.commit()
        raise HTTPException(401, SIGNED_OUT)
    if aware(row.expires_at) < now():
        raise HTTPException(401, SIGNED_OUT)
    marked = db.execute(update(RefreshToken)
                        .where(RefreshToken.token_hash == row.token_hash, RefreshToken.used_at.is_(None))
                        .values(used_at=now()))
    db.commit()
    if marked.rowcount != 1:
        raise HTTPException(401, SIGNED_OUT)
    user = db.get(User, row.user_id)
    if user is None:
        raise HTTPException(401, SIGNED_OUT)
    return user, make_refresh_token(db, user, row.family)


def forget_refresh_tokens(db, user_id):
    db.execute(delete(RefreshToken).where(RefreshToken.user_id == user_id))


def revoke_player(db, user_id):
    user = db.get(User, user_id)
    if user is None:
        return
    user.token_version += 1
    forget_refresh_tokens(db, user_id)
    db.commit()


def current_player(request, db):
    token = request.cookies.get(config.ACCESS_COOKIE)
    if not token:
        raise HTTPException(401, "Please sign in.")
    claims = read_token(token)
    if limits.is_revoked(claims["jti"]):
        raise HTTPException(401, SIGNED_OUT)
    try:
        user = db.get(User, int(claims["sub"]))
    except ValueError:
        raise HTTPException(401, SIGNED_OUT)
    if user is None or claims.get("ver") != user.token_version:
        raise HTTPException(401, SIGNED_OUT)
    return user


def _cookie(response, name, value, max_age, path):
    response.set_cookie(name, value, max_age=max_age, path=path, httponly=True,
                        secure=COOKIE_SECURE, samesite="lax")


def start_session(response, db, user, refresh_token=None):
    refresh_token = refresh_token or make_refresh_token(db, user)
    _cookie(response, config.ACCESS_COOKIE, make_access_token(user), config.ACCESS_MINUTES * 60, "/")
    _cookie(response, config.REFRESH_COOKIE, refresh_token, config.REFRESH_DAYS * 86400, "/api/auth")


def clear_session(response):
    response.delete_cookie(config.ACCESS_COOKIE, path="/", secure=COOKIE_SECURE, httponly=True, samesite="lax")
    response.delete_cookie(config.REFRESH_COOKIE, path="/api/auth", secure=COOKIE_SECURE, httponly=True,
                           samesite="lax")


def end_session(request, db):
    access = request.cookies.get(config.ACCESS_COOKIE)
    if access:
        try:
            claims = read_token(access)
            limits.revoke_jti(claims["jti"], int(claims["exp"] - time.time()) + 1)
        except HTTPException:
            pass
    refresh = request.cookies.get(config.REFRESH_COOKIE)
    if refresh:
        db.execute(delete(RefreshToken).where(RefreshToken.token_hash == _digest(refresh)))
        db.commit()
