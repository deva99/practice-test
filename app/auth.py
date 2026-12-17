import os

from fastapi import Header, HTTPException

# Maps API key -> tenant id. Loaded from env as "key1:tenant-a,key2:tenant-b".
_API_KEYS = dict(
    pair.split(":", 1) for pair in os.environ.get("API_KEYS", "").split(",") if pair
)


def get_tenant(authorization: str = Header(...)) -> str:
    key = authorization.removeprefix("Bearer ").strip()
    tenant = _API_KEYS.get(key)
    if tenant is None:
        raise HTTPException(status_code=401, detail="invalid api key")
    return tenant
