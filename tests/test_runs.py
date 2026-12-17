import os

os.environ.setdefault("API_KEYS", "test-key:tenant-a")

from unittest.mock import patch  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from app import storage  # noqa: E402
from app.main import app  # noqa: E402

client = TestClient(app)
HEADERS = {"Authorization": "Bearer test-key"}


def test_read_run_not_found():
    with patch("app.storage.get_run", side_effect=storage.NotFound("missing")):
        resp = client.get("/runs/missing", headers=HEADERS)
    assert resp.status_code == 404


def test_requires_api_key():
    resp = client.get("/runs/r1", headers={"Authorization": "Bearer wrong"})
    assert resp.status_code == 401
