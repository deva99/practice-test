from datetime import datetime

from pydantic import BaseModel


class Run(BaseModel):
    id: str
    name: str
    status: str
    prompt_tokens: int = 0
    completion_tokens: int = 0
    created_at: datetime
