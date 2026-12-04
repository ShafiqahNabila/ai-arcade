import redis
from fastapi import HTTPException

import config
from arcade import setting

client = redis.Redis.from_url(setting("REDIS_URL"), decode_responses=True)


def too_many(wait, message="Too many requests. Please wait a moment."):
    return HTTPException(429, message, headers={"Retry-After": str(max(1, wait))})


def take(rule, who):
    raise NotImplementedError


def take_daily_model_action(player_id):
    raise NotImplementedError
