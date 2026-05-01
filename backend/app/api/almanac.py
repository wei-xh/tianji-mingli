"""黄历API"""
from fastapi import APIRouter, HTTPException
from ..engines.almanac_engine import get_almanac, get_month_almanac, get_solar_terms, get_today_almanac
from ..schemas.bazi import AlmanacRequest, AlmanacMonthRequest

router = APIRouter(prefix="/api/almanac", tags=["黄历"])


@router.get("/today")
async def today():
    """获取今日黄历"""
    return get_today_almanac()


@router.post("/day")
async def day_almanac(req: AlmanacRequest):
    """获取指定日期黄历"""
    try:
        return get_almanac(req.year, req.month, req.day)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/month")
async def month_almanac(req: AlmanacMonthRequest):
    """获取整月黄历"""
    try:
        return get_month_almanac(req.year, req.month)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/solar-terms/{year}")
async def solar_terms(year: int):
    """获取全年节气"""
    try:
        return get_solar_terms(year)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
