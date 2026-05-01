"""八字排盘API"""
from fastapi import APIRouter, HTTPException
from ..engines.bazi_engine import (
    calculate_bazi,
    get_bazi_liu_nian,
    get_bazi_liu_yue,
    get_bazi_liu_ri,
)
from ..services.fortune_kline import calculate_fortune_score, generate_kline_data
from ..services.ai_analyzer import analyze_bazi, analyze_fortune_kline
from ..schemas.bazi import BaziRequest, KlineRequest, LiuNianRequest, LiuYueRequest, LiuRiRequest
from ..engines.solar_time import get_city_list

router = APIRouter(prefix="/api/bazi", tags=["八字"])


@router.post("/calculate")
async def bazi_calculate(req: BaziRequest):
    """八字排盘"""
    try:
        result = calculate_bazi(
            req.year, req.month, req.day, req.hour, req.minute,
            longitude=req.longitude, city=req.city, gender=req.gender,
            is_lunar=req.is_lunar,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/kline")
async def bazi_kline(req: KlineRequest):
    """运势K线数据"""
    try:
        bazi = calculate_bazi(
            req.year, req.month, req.day, req.hour, req.minute,
            longitude=req.longitude, city=req.city, gender=req.gender,
            is_lunar=req.is_lunar,
        )

        if req.granularity == "month" and req.target_year:
            kline = generate_kline_data(bazi, req.target_year, req.target_year, "month")
        else:
            start = req.start_year or req.year
            end = req.end_year or (req.year + 60)
            kline = generate_kline_data(bazi, start, end, "year")

        return {"bazi": bazi, "kline": kline}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def bazi_analyze(req: BaziRequest):
    """AI八字分析"""
    try:
        bazi = calculate_bazi(
            req.year, req.month, req.day, req.hour, req.minute,
            longitude=req.longitude, city=req.city, gender=req.gender,
            is_lunar=req.is_lunar,
        )
        analysis = await analyze_bazi(bazi)
        return {"bazi": bazi, "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/cities")
async def cities():
    """支持的城市列表"""
    return get_city_list()


@router.post("/liu-nian")
async def bazi_liu_nian(req: LiuNianRequest):
    """流年详情"""
    try:
        result = get_bazi_liu_nian(
            req.year, req.month, req.day, req.hour, req.minute,
            target_year=req.target_year,
            longitude=req.longitude, city=req.city, gender=req.gender,
            is_lunar=req.is_lunar,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/liu-yue")
async def bazi_liu_yue(req: LiuYueRequest):
    """流月详情（指定年份12个月）"""
    try:
        result = get_bazi_liu_yue(
            req.year, req.month, req.day, req.hour, req.minute,
            target_year=req.target_year,
            longitude=req.longitude, city=req.city, gender=req.gender,
            is_lunar=req.is_lunar,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/liu-ri")
async def bazi_liu_ri(req: LiuRiRequest):
    """流日详情"""
    try:
        result = get_bazi_liu_ri(
            req.year, req.month, req.day, req.hour, req.minute,
            target_year=req.target_year, target_month=req.target_month,
            target_day=req.target_day,
            longitude=req.longitude, city=req.city, gender=req.gender,
            is_lunar=req.is_lunar,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
