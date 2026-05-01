"""六爻API"""
from fastapi import APIRouter, HTTPException
from ..engines.liuyao_engine import calculate_liuyao
from ..services.ai_analyzer import analyze_liuyao
from ..schemas.liuyao import LiuyaoRequest

router = APIRouter(prefix="/api/liuyao", tags=["六爻"])


@router.post("/calculate")
async def liuyao_calculate(req: LiuyaoRequest):
    """六爻排盘"""
    try:
        result = calculate_liuyao(
            req.year, req.month, req.day, req.hour,
            method=req.method, manual_lines=req.manual_lines,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/analyze")
async def liuyao_analyze(req: LiuyaoRequest):
    """AI解卦"""
    try:
        result = calculate_liuyao(
            req.year, req.month, req.day, req.hour,
            method=req.method, manual_lines=req.manual_lines,
        )
        analysis = await analyze_liuyao(result, req.question or "")
        return {"liuyao": result, "analysis": analysis}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
