import json
import os
import time

import boto3
from botocore.exceptions import ClientError

BUCKET = os.environ.get("RUNS_BUCKET", "runs-dev")

# boto3 clients are thread-safe; create once and reuse across requests.
_s3 = boto3.client("s3")


class NotFound(Exception):
    pass


def _run_key(tenant_id: str, run_id: str) -> str:
    return f"runs/{tenant_id}/{run_id}.json"


def _usage_key(tenant_id: str, month: str) -> str:
    return f"usage/{tenant_id}/{month}.json"


def get_run(tenant_id: str, run_id: str) -> dict:
    try:
        obj = _s3.get_object(Bucket=BUCKET, Key=_run_key(tenant_id, run_id))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            raise NotFound(run_id) from e
        raise
    return json.loads(obj["Body"].read())


def put_run(tenant_id: str, run: dict) -> None:
    body = json.dumps(run, default=str).encode()
    for attempt in range(5):
        try:
            _s3.put_object(Bucket=BUCKET, Key=_run_key(tenant_id, run["id"]), Body=body)
            return
        except Exception:
            time.sleep(1)
    raise RuntimeError(f"failed to write run {run['id']}")


def get_usage(tenant_id: str, month: str) -> dict:
    try:
        obj = _s3.get_object(Bucket=BUCKET, Key=_usage_key(tenant_id, month))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            return {"prompt_tokens": 0, "completion_tokens": 0, "runs": 0}
        raise
    return json.loads(obj["Body"].read())


def put_usage(tenant_id: str, month: str, usage: dict) -> None:
    _s3.put_object(
        Bucket=BUCKET,
        Key=_usage_key(tenant_id, month),
        Body=json.dumps(usage).encode(),
    )
