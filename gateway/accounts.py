import hashlib
import re
import secrets

from argon2 import PasswordHasher
from email_validator import EmailNotValidError, validate_email

import config

hasher = PasswordHasher()
DUMMY_HASH = hasher.hash(secrets.token_urlsafe(16))


class AccountError(Exception):
    def __init__(self, message, status=400):
        self.message = message
        self.status = status


def clean_email(email):
    try:
        return validate_email(email.strip(), check_deliverability=False).normalized.lower()
    except EmailNotValidError:
        raise AccountError("Type a real email address.")


def check_username(username):
    raise NotImplementedError


def check_password(password, email, username):
    raise NotImplementedError


def register(db, email, username, password, again):
    raise NotImplementedError


def login(db, email, password):
    raise NotImplementedError


def request_reset(db, email):
    raise NotImplementedError


def reset_password(db, token, new_password):
    raise NotImplementedError


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()
