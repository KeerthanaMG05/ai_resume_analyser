"""Subscription data model and schemas."""

from __future__ import annotations

from datetime import datetime, timedelta
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, Enum as SqlEnum, ForeignKey, Integer
from sqlalchemy.orm import relationship

from core.database import Base


class SubscriptionPlan(str, Enum):
    FREE = "free"
    PREMIUM = "premium"


class SubscriptionStatus(str, Enum):
    FREE = "free"
    TRIAL = "trial"
    PREMIUM = "premium"
    EXPIRED = "expired"


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    plan_type = Column(SqlEnum(SubscriptionPlan), default=SubscriptionPlan.FREE, nullable=False)
    status = Column(SqlEnum(SubscriptionStatus), default=SubscriptionStatus.FREE, nullable=False)
    started_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    expires_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="subscription")

    def is_active(self) -> bool:
        if self.status in {SubscriptionStatus.PREMIUM, SubscriptionStatus.TRIAL}:
            if self.expires_at and self.expires_at < datetime.utcnow():
                return False
            return True
        return False

    def extend(self, duration_days: int) -> None:
        baseline = max(self.expires_at or datetime.utcnow(), datetime.utcnow())
        self.expires_at = baseline + timedelta(days=duration_days)
        self.status = SubscriptionStatus.PREMIUM


class SubscriptionCreate(BaseModel):
    plan_type: SubscriptionPlan = Field(default=SubscriptionPlan.FREE)
    duration_days: int | None = Field(
        default=30, description="Override duration in days for premium purchases"
    )


class SubscriptionRead(BaseModel):
    id: int
    user_id: int
    plan_type: SubscriptionPlan
    status: SubscriptionStatus
    started_at: datetime
    expires_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class SubscriptionStatusResponse(BaseModel):
    plan_type: SubscriptionPlan
    status: SubscriptionStatus
    expires_at: Optional[datetime] = None
    is_premium: bool = False



