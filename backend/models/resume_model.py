"""Database and schema models for resumes."""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel
from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from core.database import Base


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    file_path = Column(String, nullable=False)
    upload_date = Column(DateTime, default=datetime.utcnow, nullable=False)
    version = Column(String, default="1.0", nullable=False)
    resume_text = Column(Text, nullable=True)

    user = relationship("User", back_populates="resumes")
    analyses = relationship("Analysis", back_populates="resume", cascade="all, delete-orphan")


class ParsedResume(BaseModel):
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    skills: list[str] = []
    education: list[str] = []
    experience: list[str] = []
    text: Optional[str]


class ResumeRead(BaseModel):
    id: int
    user_id: int
    file_path: str
    upload_date: datetime
    version: str
    resume_text: Optional[str] = None

    model_config = {"from_attributes": True}


class ResumeUploadResponse(BaseModel):
    resume: ResumeRead
    parsed_summary: ParsedResume


