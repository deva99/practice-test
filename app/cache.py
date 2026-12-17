import time

TTL_SECONDS = 300

_store: dict = {}


def get(key):
    entry = _store.get(key)
    if entry is None:
        return None
    value, expires_at = entry
    if time.time() > expires_at:
        return None
    return value


def set(key, value):
    _store[key] = (value, time.time() + TTL_SECONDS)
