# 天机命理 - AI命理分析平台

## 项目结构
- `frontend/` - Next.js 16 前端 (TypeScript, Tailwind CSS)
- `backend/` - Python FastAPI 后端
- `shared/` - 共享类型定义

## 启动命令

### 后端
```bash
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```

### 前端
```bash
cd frontend
npm install
npm run dev
```

## API端点
- `GET /api/health` - 健康检查
- `GET /api/almanac/today` - 今日黄历
- `POST /api/almanac/day` - 指定日期黄历
- `POST /api/almanac/month` - 整月黄历
- `POST /api/bazi/calculate` - 八字排盘
- `POST /api/bazi/kline` - 运势K线数据
- `POST /api/bazi/analyze` - AI八字分析
- `GET /api/bazi/cities` - 支持的城市列表

## 技术栈
- 前端: Next.js 16, TypeScript, Tailwind CSS, ECharts
- 后端: Python FastAPI, lunar_python, ephem
- AI: Claude API (anthropic SDK)
- 支付: Stripe (积分制)

## 命理计算库
- `lunar_python` - 农历/干支/节气/八字计算
- `ephem` - 真太阳时计算(天文计算)
