"""八字相关Schema"""
from pydantic import BaseModel
from typing import Optional


class BaziRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    city: Optional[str] = None
    longitude: Optional[float] = None
    gender: int = 1  # 1=男 0=女
    is_lunar: bool = False  # 是否为农历输入


class KlineRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    city: Optional[str] = None
    longitude: Optional[float] = None
    gender: int = 1
    is_lunar: bool = False
    start_year: Optional[int] = None
    end_year: Optional[int] = None
    granularity: str = "year"  # year, month
    target_year: Optional[int] = None  # 月度K线的年份


class AlmanacRequest(BaseModel):
    year: int
    month: int
    day: int


class AlmanacMonthRequest(BaseModel):
    year: int
    month: int


class LiuNianRequest(BaseModel):
    """流年请求"""
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    city: Optional[str] = None
    longitude: Optional[float] = None
    gender: int = 1
    is_lunar: bool = False
    target_year: int  # 流年年份


class LiuYueRequest(BaseModel):
    """流月请求"""
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    city: Optional[str] = None
    longitude: Optional[float] = None
    gender: int = 1
    is_lunar: bool = False
    target_year: int  # 要查询的流月所属年份


class LiuRiRequest(BaseModel):
    """流日请求"""
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    city: Optional[str] = None
    longitude: Optional[float] = None
    gender: int = 1
    is_lunar: bool = False
    target_year: int  # 目标日 年
    target_month: int  # 目标日 月
    target_day: int  # 目标日 日
