"""Database and schema models for analysis results."""

from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, Field
from sqlalchemy import Column, DateTime, ForeignKey, Integer, JSON, Numeric, String
from sqlalchemy.orm import relationship

from core.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id"), nullable=False)
    job_title = Column(String, nullable=False)
    overall_score = Column(Numeric(5, 2), nullable=False)
    skill_score = Column(Numeric(5, 2), nullable=False)
    gap_details = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    resume = relationship("Resume", back_populates="analyses")


class AnalysisRead(BaseModel):
    id: int
    resume_id: int
    job_title: str
    overall_score: float
    skill_score: float
    gap_details: Dict[str, List[str]]
    created_at: datetime

    model_config = {"from_attributes": True}


class SkillCategoryBreakdown(BaseModel):
    category: str
    matched: int
    missing: int


class AnalysisResponse(AnalysisRead):
    similarity_score: Optional[float] = None
    matched_skills: List[str] = Field(default_factory=list)
    missing_skills: List[str] = Field(default_factory=list)
    skill_categories: List[SkillCategoryBreakdown] = Field(default_factory=list)
    premium_upgrade_message: Optional[str] = None


