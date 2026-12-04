import time
import uuid

import jwt
from fastapi import HTTPException

import config
from arcade import setting


def make_access_token(user):
    raise NotImplementedError


def read_token(token):
    raise NotImplementedError


def make_refresh_token(db, user, family=None):
    raise NotImplementedError


def rotate_refresh_token(db, token):
    raise NotImplementedError


def revoke_player(db, user_id):
    raise NotImplementedError


def current_player(request, db):
    raise NotImplementedError
