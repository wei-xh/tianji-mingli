"""支付服务 - Stripe积分制"""
import os
import json
from pathlib import Path

import stripe

stripe.api_key = os.getenv("STRIPE_SECRET_KEY", "")

# 积分包配置
CREDIT_PACKS = [
    {"id": "pack_10", "credits": 10, "price": 499, "name": "10积分包", "desc": "适合体验用户"},
    {"id": "pack_30", "credits": 30, "price": 1199, "name": "30积分包", "desc": "最受欢迎"},
    {"id": "pack_100", "credits": 100, "price": 2999, "name": "100积分包", "desc": "适合重度用户"},
]

# 功能积分消耗
FEATURE_COSTS = {
    "bazi_basic": 0,      # 基础八字排盘 - 免费
    "almanac": 0,          # 黄历查询 - 免费
    "ai_analysis": 2,      # AI八字分析
    "kline": 2,            # 运势K线图
    "pdf_report": 5,       # PDF报告
    "ziwei": 3,            # 紫微斗数
    "liuyao": 3,           # 六爻解卦
    "qimen": 3,            # 奇门遁甲
}

# 用户积分存储 (简单JSON文件，生产环境应使用数据库)
DATA_DIR = Path(__file__).parent.parent.parent / "data"


def _get_user_file(user_id: str) -> Path:
    os.makedirs(DATA_DIR, exist_ok=True)
    return DATA_DIR / f"user_{user_id}.json"


def get_user_credits(user_id: str) -> int:
    """获取用户积分余额"""
    f = _get_user_file(user_id)
    if f.exists():
        data = json.loads(f.read_text())
        return data.get("credits", 0)
    return 0


def add_credits(user_id: str, amount: int):
    """添加积分"""
    f = _get_user_file(user_id)
    data = {"credits": 0, "history": []}
    if f.exists():
        data = json.loads(f.read_text())
    data["credits"] = data.get("credits", 0) + amount
    data.setdefault("history", []).append({
        "type": "add",
        "amount": amount,
        "balance": data["credits"],
    })
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return data["credits"]


def deduct_credits(user_id: str, feature: str) -> dict:
    """扣除积分"""
    cost = FEATURE_COSTS.get(feature, 0)
    if cost == 0:
        return {"success": True, "remaining": get_user_credits(user_id)}

    f = _get_user_file(user_id)
    data = {"credits": 0, "history": []}
    if f.exists():
        data = json.loads(f.read_text())

    if data.get("credits", 0) < cost:
        return {"success": False, "error": "积分不足", "required": cost, "current": data.get("credits", 0)}

    data["credits"] -= cost
    data.setdefault("history", []).append({
        "type": "deduct",
        "feature": feature,
        "cost": cost,
        "balance": data["credits"],
    })
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return {"success": True, "remaining": data["credits"], "cost": cost}


def create_checkout_session(user_id: str, pack_id: str) -> dict:
    """创建Stripe支付会话"""
    pack = next((p for p in CREDIT_PACKS if p["id"] == pack_id), None)
    if not pack:
        return {"error": "无效的积分包"}

    try:
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": f'天机命理 - {pack["name"]}',
                        "description": f'购买{pack["credits"]}积分，用于AI分析、PDF报告等功能',
                    },
                    "unit_amount": pack["price"],
                },
                "quantity": 1,
            }],
            mode="payment",
            success_url=os.getenv("FRONTEND_URL", "http://localhost:3000") + "/pricing?success=true",
            cancel_url=os.getenv("FRONTEND_URL", "http://localhost:3000") + "/pricing?canceled=true",
            metadata={
                "user_id": user_id,
                "pack_id": pack_id,
                "credits": str(pack["credits"]),
            },
        )
        return {"url": session.url, "session_id": session.id}
    except Exception as e:
        return {"error": str(e)}


def handle_webhook(payload: bytes, sig_header: str) -> dict:
    """处理Stripe webhook"""
    webhook_secret = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    if not webhook_secret:
        return {"error": "Webhook未配置"}

    try:
        event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
    except (ValueError, stripe.error.SignatureVerificationError):
        return {"error": "无效的webhook签名"}

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        user_id = session["metadata"]["user_id"]
        credits = int(session["metadata"]["credits"])
        new_balance = add_credits(user_id, credits)
        return {"success": True, "user_id": user_id, "credits_added": credits, "balance": new_balance}

    return {"ignored": event["type"]}
