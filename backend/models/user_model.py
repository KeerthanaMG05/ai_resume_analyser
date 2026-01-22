"""Database and schema models for users."""

from datetime import datetime
from typing import TYPE_CHECKING

from pydantic import BaseModel, EmailStr
from sqlalchemy import Column, DateTime, Integer, String
from sqlalchemy.orm import relationship

from core.database import Base

if TYPE_CHECKING:  # pragma: no cover
    from models.payment_model import Payment
    from models.resume_model import Resume
    from models.subscription import Subscription


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    resumes = relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    subscription = relationship(
        "Subscription",
        back_populates="user",
        cascade="all, delete-orphan",
        uselist=False,
    )
    payments = relationship("Payment", back_populates="user", cascade="all, delete-orphan")


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str | None = None


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserRead(BaseModel):
    id: int
    email: EmailStr
    full_name: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

