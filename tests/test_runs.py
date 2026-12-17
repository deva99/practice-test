import os

os.environ.setdefault("API_KEYS", "test-key:tenant-a")

from unittest.mock import patch  # noqa: E402

from fastapi.testclient import TestClient  # noqa: E402

from app import cache, storage  # noqa: E402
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


def test_read_run_served_from_cache():
    run = {
        "id": "r2",
        "name": "qa-chain",
        "status": "success",
        "prompt_tokens": 12,
        "completion_tokens": 30,
        "created_at": "2026-12-01T10:00:00",
    }
    cache.set("r2", run)
    resp = client.get("/runs/r2", headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json()["name"] == "qa-chain"


@patch("app.storage.put_usage")
@patch(
    "app.storage.get_usage",
    return_value={"prompt_tokens": 0, "completion_tokens": 0, "runs": 0},
)
@patch("app.storage.put_run")
def test_ingest_batch(mock_put_run, mock_get_usage, mock_put_usage):
    payload = {
        "runs": [
            {
                "id": "r1",
                "name": "agent",
                "status": "success",
                "prompt_tokens": 10,
                "completion_tokens": 5,
            }
        ]
    }
    resp = client.post("/runs/batch", json=payload, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json() == {"accepted": 1}
