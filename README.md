# 天机命理 - AI命理分析平台

将传统八字命理与现代数据可视化完美融合，人生运势如K线般清晰可见。

## 核心功能

- **黄历·万年历** - 传统黄历、24节气、宜忌、五行、星宿、纳音
- **八字排盘** - 真太阳时精准排盘、四柱十神、藏干、纳音、大运、神煞
- **运势K线** - 人生运势K线可视化（红涨绿跌），直观展示人生起伏
- **AI深度分析** - 基于MiMo大模型的专业命理分析，覆盖事业/财运/婚恋/子女/六亲/健康六大维度，含大运流年走势预测
- **流年/流月/流日** - 精确到日的运势查询
- **六爻排盘** - 六爻起卦与AI智能解卦
- **奇门遁甲** - 奇门排盘、格局分析与AI预测
- **省市县定位** - 325+城市三级联动选择，自动计算真太阳时

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Next.js 16, TypeScript, Tailwind CSS 4, ECharts |
| 后端 | Python FastAPI, SQLAlchemy, lunar_python, ephem |
| AI | MiMo-V2.5-Pro (OpenAI兼容API) |
| 数据库 | SQLite (开发) / PostgreSQL (生产) |
| 认证 | JWT (python-jose + passlib/bcrypt) |

## 快速开始

### 1. 启动后端

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量（复制并编辑.env文件）
cp .env.example .env
# 编辑 .env，填入你的 MIMO_API_KEY

# 启动服务（默认端口9000）
python -m uvicorn app.main:app --reload --port 9000
```

后端启动后会自动：
- 创建SQLite数据库
- 初始化数据库表
- 创建默认管理员账户 (admin / 123456)

### 2. 启动前端

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问 http://localhost:3000

## 环境变量

### 后端 (`backend/.env`)

```env
# MiMo AI 配置（必填，用于AI分析功能）
MIMO_API_KEY=your_api_key_here
MIMO_BASE_URL=https://token-plan-cn.xiaomimimo.com/v1
MIMO_MODEL=mimo-v2.5-pro

# JWT 认证密钥（生产环境请更换）
JWT_SECRET_KEY=your-secret-key

# Stripe 支付（可选）
STRIPE_SECRET_KEY=sk_test_xxx
STRIPE_PUBLISHABLE_KEY=pk_test_xxx

# 数据库（可选，默认SQLite）
# DATABASE_URL=postgresql://user:pass@localhost/tianji
```

### 前端 (`frontend/.env.local`)

```env
NEXT_PUBLIC_API_URL=http://localhost:9000
```

## API端点

| 方法 | 路径 | 说明 |
|------|------|------|
| `GET` | `/api/health` | 健康检查 |
| `POST` | `/api/auth/register` | 用户注册 |
| `POST` | `/api/auth/login` | 用户登录 |
| `GET` | `/api/auth/me` | 获取当前用户信息 |
| `GET` | `/api/almanac/today` | 今日黄历 |
| `POST` | `/api/almanac/day` | 指定日期黄历 |
| `POST` | `/api/almanac/month` | 整月黄历 |
| `POST` | `/api/bazi/calculate` | 八字排盘 |
| `POST` | `/api/bazi/kline` | 运势K线数据 |
| `POST` | `/api/bazi/analyze` | AI八字深度分析 |
| `POST` | `/api/bazi/liu-nian` | 流年运势 |
| `POST` | `/api/bazi/liu-yue` | 流月运势 |
| `POST` | `/api/bazi/liu-ri` | 流日运势 |
| `GET` | `/api/bazi/cities` | 城市列表 |
| `POST` | `/api/liuyao/calculate` | 六爻起卦 |
| `POST` | `/api/liuyao/analyze` | AI六爻解卦 |
| `POST` | `/api/qimen/calculate` | 奇门排盘 |
| `POST` | `/api/qimen/analyze` | AI奇门分析 |

## 项目结构

```
tianji-mingli/
├── frontend/                  # Next.js 前端
│   ├── src/
│   │   ├── app/               # 页面路由
│   │   │   ├── page.tsx       # 首页
│   │   │   ├── bazi/          # 八字排盘
│   │   │   ├── almanac/       # 黄历
│   │   │   ├── liuyao/        # 六爻
│   │   │   ├── qimen/         # 奇门遁甲
│   │   │   ├── login/         # 登录
│   │   │   ├── register/      # 注册
│   │   │   └── pricing/       # 定价
│   │   ├── components/        # 组件
│   │   └── lib/               # 工具库 (api.ts, auth.tsx)
│   └── package.json
├── backend/                   # FastAPI 后端
│   ├── app/
│   │   ├── api/               # API路由
│   │   ├── engines/           # 命理计算引擎
│   │   ├── models/            # 数据库模型
│   │   ├── schemas/           # Pydantic Schema
│   │   ├── services/          # 业务服务 (AI/支付/PDF)
│   │   ├── database.py        # 数据库连接
│   │   └── main.py            # FastAPI入口
│   └── requirements.txt
└── README.md
```

## 盈利模式

| 类型 | 价格 | 说明 |
|------|------|------|
| 免费 | - | 基础黄历、基础八字排盘 |
| AI深度分析 | 2积分 | 六维度命理分析报告 |
| PDF报告 | 5积分 | 可下载的专业命理报告 |
| 六爻/奇门 | 3积分 | AI智能解卦 |

积分包定价：10积分/$4.99, 30积分/$11.99, 100积分/$29.99

## 许可证

MIT License
