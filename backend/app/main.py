"""FastAPI 主入口"""
import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api.almanac import router as almanac_router
from .api.bazi import router as bazi_router
from .api.report import router as report_router
from .api.payment import router as payment_router
from .api.ziwei import router as ziwei_router
from .api.liuyao import router as liuyao_router
from .api.qimen import router as qimen_router
from .api.auth import router as auth_router
from .database import init_db

app = FastAPI(
    title="天机命理 - AI命理分析平台",
    description="八字排盘、运势K线、黄历、紫微斗数、六爻、奇门遁甲",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 静态文件
os.makedirs("backend/static", exist_ok=True)
app.mount("/static", StaticFiles(directory="backend/static"), name="static")

# 注册路由
app.include_router(almanac_router)
app.include_router(bazi_router)
app.include_router(report_router)
app.include_router(payment_router)
app.include_router(ziwei_router)
app.include_router(liuyao_router)
app.include_router(qimen_router)
app.include_router(auth_router)

# 初始化数据库
init_db()


@app.get("/api/health")
async def health():
    return {"status": "ok", "version": "1.0.0"}
