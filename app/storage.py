import json
import os

import boto3
from botocore.exceptions import ClientError

BUCKET = os.environ.get("RUNS_BUCKET", "runs-dev")

# boto3 clients are thread-safe; create once and reuse across requests.
_s3 = boto3.client("s3")


class NotFound(Exception):
    pass


def _run_key(tenant_id: str, run_id: str) -> str:
    return f"runs/{tenant_id}/{run_id}.json"


def get_run(tenant_id: str, run_id: str) -> dict:
    try:
        obj = _s3.get_object(Bucket=BUCKET, Key=_run_key(tenant_id, run_id))
    except ClientError as e:
        if e.response["Error"]["Code"] == "NoSuchKey":
            raise NotFound(run_id) from e
        raise
    return json.loads(obj["Body"].read())
