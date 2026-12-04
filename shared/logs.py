import json
import logging
import sys
import time
import uuid

SERVICE_NAME = "YOUR_SERVICE"
NEVER_LOG = {"password", "token", "api_key", "secret", "authorization", "cookie"}
MAX_FIELD_LENGTH = 300


def new_request_id():
    return "req_" + uuid.uuid4().hex[:12]


def clean_fields(fields):
    raise NotImplementedError


def log_event(level, event, request_id, **fields):
    raise NotImplementedError


def timed_model_call(game, step, request_id, call):
    raise NotImplementedError
