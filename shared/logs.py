import json
import logging
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from logging.handlers import TimedRotatingFileHandler
from pathlib import Path

import recorder

SERVICE_NAME = os.environ.get("SERVICE_NAME", "") or "YOUR_SERVICE"
NEVER_LOG = {"password", "token", "api_key", "secret", "authorization", "cookie", "email", "prompt", "hash"}
MAX_FIELD_LENGTH = 300
LOG_DIR = os.environ.get("LOG_DIR", "")
KEEP_DAYS = 7

_logger = logging.getLogger("arcade")
_level = (os.environ.get("LOG_LEVEL") or "INFO").strip().upper()
_logger.setLevel(_level if _level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL") else "INFO")
_logger.propagate = False
if not _logger.handlers:
    _logger.addHandler(logging.StreamHandler(sys.stdout))
    if LOG_DIR:
        Path(LOG_DIR).mkdir(parents=True, exist_ok=True)
        _logger.addHandler(TimedRotatingFileHandler(Path(LOG_DIR) / f"{SERVICE_NAME}.log", when="midnight",
                                                    backupCount=KEEP_DAYS, encoding="utf-8"))


def new_request_id():
    return "req_" + uuid.uuid4().hex[:12]


def _secret_name(name):
    lowered = name.lower()
    return lowered in NEVER_LOG or any(part in NEVER_LOG for part in lowered.split("_"))


def clean_fields(fields):
    cleaned = {}
    for name, value in fields.items():
        if _secret_name(name):
            cleaned[name] = "[hidden]"
            continue
        if isinstance(value, str) and len(value) > MAX_FIELD_LENGTH:
            value = value[:MAX_FIELD_LENGTH] + "..."
        cleaned[name] = value
    return cleaned


def log_event(level, event, request_id, **fields):
    line = {
        "time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "service": SERVICE_NAME,
        "level": level.upper(),
        "event": event,
        "request_id": request_id,
        **clean_fields(fields),
    }
    _logger.log(logging.getLevelName(level.upper()), json.dumps(line, default=str))


def timed_model_call(game, step, request_id, call, player=None, game_ref=None):
    started = time.time()
    try:
        result, input_tokens, output_tokens, model = call()
    except Exception as error:
        recorder.record(game, step, started, 0, 0, "unknown", outcome="error")
        log_event("error", "model_call", request_id, game=game, step=step, outcome="error",
                  reason=type(error).__name__, latency_ms=int((time.time() - started) * 1000),
                  player=player, game_ref=game_ref)
        raise
    recorder.record(game, step, started, input_tokens, output_tokens, model)
    log_event("info", "model_call", request_id, game=game, step=step, outcome="ok", model=model,
              input_tokens=input_tokens, output_tokens=output_tokens,
              latency_ms=int((time.time() - started) * 1000), cost=recorder.cost_of(input_tokens, output_tokens),
              player=player, game_ref=game_ref)
    return result
