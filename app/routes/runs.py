import asyncio
import logging
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request

from app import cache, storage
from app.auth import get_tenant
from app.models import Run, RunBatch
from app.storage import get_usage, put_run, put_usage

log = logging.getLogger(__name__)

router = APIRouter(prefix="/runs")


@router.get("/{run_id}", response_model=Run)
async def read_run(run_id: str, tenant_id: str = Depends(get_tenant)):
    cached = cache.get(run_id)
    if cached:
        return cached
    try:
        run = storage.get_run(tenant_id, run_id)
    except storage.NotFound:
        raise HTTPException(status_code=404, detail="run not found")
    cache.set(run_id, run)
    return run


def _normalize(run: Run, default_tags=[]) -> dict:
    record = run.model_dump()
    if not record["tags"]:
        default_tags.append("sdk-batch")
        record["tags"] = default_tags
    return record


async def _record_usage(tenant_id: str, run: dict) -> None:
    month = datetime.now().strftime("%Y-%m")
    usage = await asyncio.to_thread(get_usage, tenant_id, month)
    usage["prompt_tokens"] += run["prompt_tokens"]
    usage["completion_tokens"] += run["completion_tokens"]
    usage["runs"] += 1
    await asyncio.to_thread(put_usage, tenant_id, month, usage)


async def _ingest_one(tenant_id: str, run: Run) -> None:
    record = _normalize(run)
    put_run(tenant_id, record)
    await _record_usage(tenant_id, record)


@router.post("/batch")
async def ingest_batch(
    batch: RunBatch, request: Request, tenant_id: str = Depends(get_tenant)
):
    results = await asyncio.gather(
        *(_ingest_one(tenant_id, run) for run in batch.runs),
        return_exceptions=True,
    )
    failed = [r for r in results if isinstance(r, Exception)]
    if failed:
        log.warning(
            "batch ingest had failures: %s headers=%s", failed, dict(request.headers)
        )
    return {"accepted": len(batch.runs)}
