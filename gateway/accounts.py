import hashlib
import re
import secrets
import string
from datetime import timedelta

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError
from email_validator import EmailNotValidError, validate_email
from sqlalchemy import delete, func, select, update
from sqlalchemy.exc import IntegrityError

import config
import mailer
import results
import security
from db import ResetToken, User, aware, now

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(16))
WRONG_LOGIN = "Email or password is wrong."
GAME_ID_ALPHABET = string.ascii_uppercase + string.digits


class AccountError(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.message = message
        self.status = status


def clean_email(email):
    try:
        return validate_email(email.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        raise AccountError("Type a real email address.")


def check_username(username):
    if not isinstance(username, str) or not re.fullmatch(config.USERNAME_PATTERN, username):
        raise AccountError("Usernames are 3 to 20 letters, numbers or underscores.")
    lowered = username.lower()
    if lowered in {name.lower() for name in config.RESERVED_NAMES}:
        raise AccountError("That username is reserved. Please choose another.")
    if any(part in lowered for part in config.BLOCKED_NAME_PARTS):
        raise AccountError("That username is not allowed. Please choose another.")


def check_password(password, email, username):
    if not isinstance(password, str) or len(password) < config.MIN_PASSWORD:
        raise AccountError(f"Passwords need at least {config.MIN_PASSWORD} characters.")
    if len(password) > config.MAX_PASSWORD:
        raise AccountError(f"Passwords can have at most {config.MAX_PASSWORD} characters.")
    lowered = password.lower()
    if lowered in config.COMMON_PASSWORDS:
        raise AccountError("That password is too common. Please choose another.")
    if lowered == (email or "").lower() or lowered == (username or "").lower():
        raise AccountError("Your password must not be your email or username.")


def verify_password(stored_hash, password):
    try:
        return hasher.verify(stored_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def new_game_id():
    return "TQ-" + "".join(secrets.choice(GAME_ID_ALPHABET) for _ in range(8))


def find_user(db, email):
    return db.scalar(select(User).where(func.lower(User.email) == email.lower()))


def register(db, email, username, password, again):
    email = clean_email(email)
    username = (username or "").strip()
    check_username(username)
    check_password(password, email, username)
    if password != again:
        raise AccountError("The two passwords do not match.")
    user = User(email=email, username=username, game_id=new_game_id(), password_hash=hasher.hash(password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AccountError("That email or username is taken.", 409)
    return user


def login(db, email, password):
    try:
        email = clean_email(email)
    except AccountError:
        email = None
    user = find_user(db, email) if email else None
    if user is None or not isinstance(password, str) or len(password) > config.MAX_PASSWORD:
        verify_password(DUMMY_HASH, password if isinstance(password, str) else "")
        raise AccountError(WRONG_LOGIN, 401)
    if not verify_password(user.password_hash, password):
        raise AccountError(WRONG_LOGIN, 401)
    if hasher.check_needs_rehash(user.password_hash):
        user.password_hash = hasher.hash(password)
        db.commit()
    return user


def request_reset(db, email):
    try:
        email = clean_email(email)
    except AccountError:
        return
    user = find_user(db, email)
    if user is None:
        return
    token = secrets.token_urlsafe(32)
    db.add(ResetToken(token_hash=digest(token), user_id=user.id,
                      expires_at=now() + timedelta(minutes=config.RESET_MINUTES)))
    db.commit()
    mailer.send_reset_link_later(user.email, token)


def reset_password(db, token, new_password):
    invalid = AccountError("This reset link is not valid any more. Ask for a new one.")
    row = db.get(ResetToken, digest(token or ""))
    if row is None or row.used_at is not None or aware(row.expires_at) < now():
        raise invalid
    user = db.get(User, row.user_id)
    if user is None:
        raise invalid
    check_password(new_password, user.email, user.username)
    marked = db.execute(
        update(ResetToken)
        .where(ResetToken.token_hash == row.token_hash, ResetToken.used_at.is_(None))
        .values(used_at=now())
    )
    if marked.rowcount != 1:
        db.rollback()
        raise invalid
    db.execute(
        update(ResetToken)
        .where(ResetToken.user_id == user.id, ResetToken.used_at.is_(None))
        .values(used_at=now())
    )
    user.password_hash = hasher.hash(new_password)
    db.commit()
    security.revoke_player(db, user.id)
    return user


def require_current_password(user, password):
    if not verify_password(user.password_hash, password or ""):
        raise AccountError("Your current password is wrong.")


def change_password(db, user, current, new_password, again):
    require_current_password(user, current)
    check_password(new_password, user.email, user.username)
    if new_password != again:
        raise AccountError("The two passwords do not match.")
    user.password_hash = hasher.hash(new_password)
    db.commit()
    security.revoke_player(db, user.id)
    return user


def change_username(db, user, current, new_username):
    require_current_password(user, current)
    new_username = (new_username or "").strip()
    check_username(new_username)
    user.username = new_username
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise AccountError("That username is taken.", 409)
    results.clear_cache()
    return user


def delete_account(db, user, password):
    require_current_password(user, password)
    db.execute(delete(results.Result).where(results.Result.user_id == user.id))
    db.execute(delete(ResetToken).where(ResetToken.user_id == user.id))
    security.forget_refresh_tokens(db, user.id)
    db.delete(user)
    db.commit()
    results.clear_cache()


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()
