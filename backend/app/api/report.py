"""PDF报告API"""
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from ..engines.bazi_engine import calculate_bazi
from ..services.fortune_kline import generate_kline_data
from ..services.ai_analyzer import analyze_bazi
from ..services.pdf_report import generate_bazi_report
from ..schemas.bazi import BaziRequest

router = APIRouter(prefix="/api/report", tags=["报告"])


@router.post("/bazi")
async def bazi_report(req: BaziRequest):
    """生成八字命理PDF报告"""
    try:
        # 1. 计算八字
        bazi = calculate_bazi(
            req.year, req.month, req.day, req.hour, req.minute,
            longitude=req.longitude, city=req.city, gender=req.gender,
        )

        # 2. 生成K线数据
        kline = generate_kline_data(bazi, req.year, req.year + 60, "year")

        # 3. AI分析
        analysis = await analyze_bazi(bazi)

        # 4. 生成PDF
        pdf_bytes = generate_bazi_report(bazi, kline, analysis)

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f'attachment; filename="bazi_report_{req.year}{req.month:02d}{req.day:02d}.pdf"'
            },
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
