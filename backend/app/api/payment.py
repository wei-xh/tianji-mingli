"""支付API"""
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from ..services.payment import (
    CREDIT_PACKS, FEATURE_COSTS,
    get_user_credits, add_credits, deduct_credits,
    create_checkout_session, handle_webhook,
)

router = APIRouter(prefix="/api/payment", tags=["支付"])


class CheckoutRequest(BaseModel):
    user_id: str
    pack_id: str


class DeductRequest(BaseModel):
    user_id: str
    feature: str


@router.get("/packs")
async def get_packs():
    """获取积分包列表"""
    return CREDIT_PACKS


@router.get("/features")
async def get_features():
    """获取功能积分消耗"""
    return FEATURE_COSTS


@router.get("/credits/{user_id}")
async def credits(user_id: str):
    """查询用户积分余额"""
    return {"user_id": user_id, "credits": get_user_credits(user_id)}


@router.post("/deduct")
async def deduct(req: DeductRequest):
    """扣除积分"""
    result = deduct_credits(req.user_id, req.feature)
    if not result["success"]:
        raise HTTPException(status_code=402, detail=result)
    return result


@router.post("/checkout")
async def checkout(req: CheckoutRequest):
    """创建Stripe支付会话"""
    result = create_checkout_session(req.user_id, req.pack_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/webhook")
async def webhook(request: Request):
    """Stripe webhook回调"""
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    result = handle_webhook(payload, sig)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/add-test-credits")
async def add_test_credits(user_id: str, amount: int = 10):
    """测试接口：添加积分（仅开发环境）"""
    new_balance = add_credits(user_id, amount)
    return {"user_id": user_id, "credits_added": amount, "balance": new_balance}
