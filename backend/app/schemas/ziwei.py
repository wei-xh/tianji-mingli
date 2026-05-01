"""紫微斗数Schema"""
from pydantic import BaseModel


class ZiweiRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    gender: int = 1  # 1=男 0=女
    is_lunar: bool = False  # 是否为农历输入
