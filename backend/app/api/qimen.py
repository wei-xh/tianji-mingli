"""奇门遁甲API"""
from fastapi import APIRouter, HTTPException
from ..engines.qimen_engine import calculate_qimen
from ..services.ai_analyzer import analyze_qimen
from ..schemas.qimen import QimenRequest

router = APIRouter(prefix="/api/qimen", tags=["奇门遁甲"])


@router.post("/calculate")
async def qimen_calculate(req: QimenRequest):
    """奇门遁甲排盘"""
    try:
        result = calculate_qimen(req.year, req.month, req.day, req.hour)
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def qimen_analyze(req: QimenRequest):
    """AI分析奇门盘"""
    try:
        result = calculate_qimen(req.year, req.month, req.day, req.hour)
        analysis = await analyze_qimen(result, req.question or "")
        return {"qimen": result, "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
