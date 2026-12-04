import math
import threading
import time
import uuid
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException

import config
from arcade import setting


def now():
    return time.time()


class MemoryStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.windows = {}
        self.values = {}

    def window(self, key, seconds, moment):
        with self.lock:
            hits = [t for t in self.windows.get(key, []) if t > moment - seconds]
            self.windows[key] = hits
            return list(hits)

    def add(self, key, moment, seconds):
        with self.lock:
            self.windows.setdefault(key, []).append(moment)

    def incr(self, key, ttl):
        with self.lock:
            value, expires = self.values.get(key, (0, 0))
            if expires <= now():
                value, expires = 0, now() + ttl
            value += 1
            self.values[key] = (value, expires)
            return value

    def set(self, key, ttl):
        with self.lock:
            self.values[key] = (1, now() + ttl)

    def exists(self, key):
        with self.lock:
            value = self.values.get(key)
            return value is not None and value[1] > now()


class RedisStore:
    def __init__(self, url):
        import redis
        self.client = redis.Redis.from_url(url, decode_responses=True)

    def window(self, key, seconds, moment):
        pipe = self.client.pipeline()
        pipe.zremrangebyscore(key, 0, moment - seconds)
        pipe.zrange(key, 0, -1, withscores=True)
        return [score for _, score in pipe.execute()[1]]

    def add(self, key, moment, seconds):
        pipe = self.client.pipeline()
        pipe.zadd(key, {f"{moment}:{uuid.uuid4().hex[:8]}": moment})
        pipe.expire(key, math.ceil(seconds))
        pipe.execute()

    def incr(self, key, ttl):
        value = self.client.incr(key)
        if value == 1:
            self.client.expire(key, ttl)
        return value

    def set(self, key, ttl):
        self.client.set(key, "1", ex=max(1, int(ttl)))

    def exists(self, key):
        return bool(self.client.exists(key))


REDIS_URL = setting("REDIS_URL", "")
store = RedisStore(REDIS_URL) if REDIS_URL else MemoryStore()
SHARED = bool(REDIS_URL)


def reset_memory():
    global store
    if not SHARED:
        store = MemoryStore()


def too_many(wait, message="Too many requests. Please wait a moment."):
    return HTTPException(429, message, headers={"Retry-After": str(max(1, wait))})


def check(rule, who):
    size, seconds = config.LIMITS[rule]
    moment = now()
    hits = store.window(f"rl:{rule}:{who}", seconds, moment)
    if len(hits) >= size:
        raise too_many(math.ceil(min(hits) + seconds - moment))


def hit(rule, who):
    _, seconds = config.LIMITS[rule]
    store.add(f"rl:{rule}:{who}", now(), seconds)


def take(rule, who):
    check(rule, who)
    hit(rule, who)


def seconds_to_midnight():
    moment = datetime.now(timezone.utc)
    midnight = (moment + timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    return math.ceil((midnight - moment).total_seconds())


def take_daily_model_action(player_id):
    today = datetime.now(timezone.utc).date().isoformat()
    used = store.incr(f"daily:{today}:{player_id}", 2 * 86400)
    if used > config.DAILY_MODEL_ACTIONS:
        raise too_many(seconds_to_midnight(), "Today's play budget is used up. Come back tomorrow.")


def revoke_jti(jti, seconds):
    store.set(f"revoked:{jti}", max(1, seconds))


def is_revoked(jti):
    return store.exists(f"revoked:{jti}")
