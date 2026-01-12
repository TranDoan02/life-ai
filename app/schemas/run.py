from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class RunCreate(BaseModel):
    rounds: int = 3
    candidates_per_round: int = 50
    max_violations: int = 1


class RunResponse(BaseModel):
    id: str
    status: str
    created_at: datetime
    finished_at: Optional[datetime] = None
    rounds: int
    candidates_per_round: int
    max_violations: int
    total_generated: int
    total_screened: int
    final_count: int
    
    class Config:
        from_attributes = True


class RunStartResponse(BaseModel):
    run_id: str
    task_id: str
    status: str
