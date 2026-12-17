from fastapi import APIRouter, Depends, HTTPException

from app import storage
from app.auth import get_tenant
from app.models import Run

router = APIRouter(prefix="/runs")


@router.get("/{run_id}", response_model=Run)
def read_run(run_id: str, tenant_id: str = Depends(get_tenant)):
    try:
        return storage.get_run(tenant_id, run_id)
    except storage.NotFound:
        raise HTTPException(status_code=404, detail="run not found")
