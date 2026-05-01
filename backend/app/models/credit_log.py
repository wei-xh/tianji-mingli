"""积分流水记录模型"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from ..database import Base


class CreditLog(Base):
    __tablename__ = "credit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    action = Column(String(20), nullable=False)  # purchase / deduct / grant
    amount = Column(Integer, nullable=False)  # 正数=增加，负数=扣除
    feature = Column(String(50), nullable=True)  # ai_analysis, pdf_report, etc.
    balance_after = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
