"""六爻Schema"""
from pydantic import BaseModel
from typing import Optional


class LiuyaoRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    method: str = "time"  # time, manual
    manual_lines: Optional[list] = None
    question: Optional[str] = None
