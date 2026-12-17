import logging

from fastapi import FastAPI

from app.routes import runs

logging.basicConfig(level=logging.INFO)

app = FastAPI(title="runs-service")
app.include_router(runs.router)


@app.get("/healthz")
def healthz():
    return {"ok": True}
