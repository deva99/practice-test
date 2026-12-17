from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class Run(BaseModel):
    id: str
    name: str
    status: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    created_at: datetime = datetime.now()
    tags: list[str] = []
    metadata: dict = {}


class RunBatch(BaseModel):
    runs: list[Run]
