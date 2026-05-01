"""紫微斗数API"""
from fastapi import APIRouter, HTTPException
from ..engines.ziwei_engine import calculate_ziwei
from ..services.ai_analyzer import analyze_ziwei
from ..schemas.ziwei import ZiweiRequest

router = APIRouter(prefix="/api/ziwei", tags=["紫微斗数"])


@router.post("/calculate")
async def ziwei_calculate(req: ZiweiRequest):
    """紫微斗数排盘 (含大运、流年、流月、流日、流时)"""
    try:
        result = calculate_ziwei(
            req.year, req.month, req.day, req.hour, req.gender,
            is_lunar=req.is_lunar,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def ziwei_analyze(req: ZiweiRequest):
    """AI分析紫微命盘"""
    try:
        result = calculate_ziwei(
            req.year, req.month, req.day, req.hour, req.gender,
            is_lunar=req.is_lunar,
        )
        analysis = await analyze_ziwei(result)
        return {"ziwei": result, "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/da-yun")
async def ziwei_da_yun(req: ZiweiRequest):
    """获取大运数据"""
    try:
        result = calculate_ziwei(
            req.year, req.month, req.day, req.hour, req.gender,
            is_lunar=req.is_lunar,
        )
        return {
            "ming_gong": result["ming_gong"],
            "wu_xing_ju": result["wu_xing_ju"],
            "da_yun": result["da_yun"],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/liu-nian")
async def ziwei_liu_nian(req: ZiweiRequest):
    """获取流年数据"""
    try:
        result = calculate_ziwei(
            req.year, req.month, req.day, req.hour, req.gender,
            is_lunar=req.is_lunar,
        )
        return {
            "liu_nian": result["liu_nian"],
            "lunar": result["lunar"],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/liu-yue")
async def ziwei_liu_yue(req: ZiweiRequest):
    """获取流月数据"""
    try:
        result = calculate_ziwei(
            req.year, req.month, req.day, req.hour, req.gender,
            is_lunar=req.is_lunar,
        )
        return {
            "liu_yue": result["liu_yue"],
            "lunar": result["lunar"],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/liu-ri")
async def ziwei_liu_ri(req: ZiweiRequest):
    """获取流日数据"""
    try:
        result = calculate_ziwei(
            req.year, req.month, req.day, req.hour, req.gender,
            is_lunar=req.is_lunar,
        )
        return {
            "liu_ri": result["liu_ri"],
            "liu_shi": result["liu_shi"],
            "lunar": result["lunar"],
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
