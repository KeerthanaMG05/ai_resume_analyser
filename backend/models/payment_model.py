"""Payment tracking models and schemas."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel
from sqlalchemy import JSON, Column, DateTime, Enum as SqlEnum, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import relationship

from core.database import Base
from models.subscription import SubscriptionPlan


class PaymentProvider(str, Enum):
    RAZORPAY = "razorpay"
    STRIPE = "stripe"
    UPI = "upi"


class PaymentStatus(str, Enum):
    CREATED = "created"
    PENDING = "pending"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    PENDING_MANUAL = "pending_manual"


class Payment(Base):
    __tablename__ = "payments"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    plan_type = Column(SqlEnum(SubscriptionPlan), nullable=False)
    provider = Column(SqlEnum(PaymentProvider), nullable=False)
    status = Column(SqlEnum(PaymentStatus), default=PaymentStatus.CREATED, nullable=False)
    amount_minor = Column(Integer, nullable=False)
    currency = Column(String, nullable=False, default="INR")
    order_id = Column(String, nullable=True, index=True)
    payment_id = Column(String, nullable=True, index=True)
    receipt_id = Column(String, nullable=True)
    metadata_json = Column("metadata", JSON, nullable=True)
    screenshot_path = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    user = relationship("User", back_populates="payments")


class PaymentOrderResponse(BaseModel):
    provider: PaymentProvider
    order_id: Optional[str] = None
    amount_minor: int
    currency: str


