"""奇门遁甲Schema"""
from pydantic import BaseModel
from typing import Optional


class QimenRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    question: Optional[str] = None
