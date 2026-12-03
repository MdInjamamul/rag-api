import json

import redis

from app.config import settings

r = redis.from_url(settings.redis_url, decode_responses=True)
MAX_MESSAGES = 10
TTL_SECONDS = 60 * 60 * 24


def _key(session_id: str) -> str:
    return f"chat:{session_id}"


def get_history(session_id: str) -> list[dict]:
    return [json.loads(m) for m in r.lrange(_key(session_id), 0, -1)]


def add_messages(session_id: str, *messages: dict) -> None:
    key = _key(session_id)
    for message in messages:
        r.rpush(key, json.dumps(message))
    r.ltrim(key, -MAX_MESSAGES, -1)
    r.expire(key, TTL_SECONDS)