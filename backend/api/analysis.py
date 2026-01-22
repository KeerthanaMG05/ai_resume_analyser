"""Endpoints for resume analysis and storage."""

import logging
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from models.analysis_model import Analysis, AnalysisRead, AnalysisResponse, SkillCategoryBreakdown
from models.resume_model import Resume
from models.user_model import User
from services import job_scraper, nlp_service


router = APIRouter()
logger = logging.getLogger(__name__)


class AnalysisRequest(BaseModel):
    resume_id: int
    job_title: str
    job_description: str


class JobDescriptionRequest(BaseModel):
    url: HttpUrl


class JobDescriptionResponse(BaseModel):
    title: str
    description: str


class InterviewQuestionRequest(BaseModel):
    resume_text: str
    job_description: str


class InterviewQuestionResponse(BaseModel):
    technical: List[str]
    hr: List[str]
    role_specific: List[str]


def _build_premium_payload(nlp_result: Dict[str, object]) -> Dict[str, object]:
    return {
        "similarity_score": nlp_result.get("similarity_score"),
        "matched_skills": nlp_result.get("matching_skills", []),
        "missing_skills": nlp_result.get("missing_skills", []),
        "skill_categories": [
            SkillCategoryBreakdown(**category) for category in nlp_result.get("skill_categories", [])
        ],
    }


@router.post("/analyze", response_model=AnalysisResponse, status_code=status.HTTP_201_CREATED)
async def analyze_resume(
    request: AnalysisRequest,
    http_request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisResponse:
    resume = (
        db.query(Resume)
        .filter(Resume.id == request.resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if resume is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")

    if not resume.resume_text:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Resume text not available for analysis",
        )

    nlp_result = nlp_service.analyze_resume(resume.resume_text, request.job_description)
    logger.info(
        "Analysis computed for resume_id=%s, overall=%s, skill=%s",
        resume.id,
        nlp_result["overall_score"],
        nlp_result["skill_score"],
    )

    analysis = Analysis(
        resume_id=resume.id,
        job_title=request.job_title,
        overall_score=nlp_result["overall_score"],
        skill_score=nlp_result["skill_score"],
        gap_details=nlp_result["gap_details"],
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)

    response_payload = AnalysisResponse(**AnalysisRead.model_validate(analysis).model_dump())

    subscription_state = getattr(http_request.state, "subscription", {})
    is_premium = subscription_state.get("is_premium", False)

    if is_premium:
        premium_data = _build_premium_payload(nlp_result)
        response_payload.similarity_score = premium_data["similarity_score"]
        response_payload.matched_skills = premium_data["matched_skills"]
        response_payload.missing_skills = premium_data["missing_skills"]
        response_payload.skill_categories = premium_data["skill_categories"]
    else:
        response_payload.premium_upgrade_message = (
            "Upgrade to Premium to unlock live graphs, matched skill insights, and automation."
        )

    return response_payload


@router.post("/fetch-job-description", response_model=JobDescriptionResponse)
async def fetch_job_description(
    payload: JobDescriptionRequest,
    current_user: User = Depends(get_current_user),
) -> JobDescriptionResponse:
    try:
        scraped = job_scraper.fetch_job_description(payload.url)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    return JobDescriptionResponse(**scraped)


@router.post("/interview-questions", response_model=InterviewQuestionResponse)
async def generate_interview_questions(
    payload: InterviewQuestionRequest,
    current_user: User = Depends(get_current_user),
) -> InterviewQuestionResponse:
    questions = nlp_service.generate_interview_questions(payload.resume_text, payload.job_description)
    return InterviewQuestionResponse(**questions)


@router.get("/{analysis_id}", response_model=AnalysisRead)
async def get_analysis(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AnalysisRead:
    analysis = (
        db.query(Analysis)
        .join(Analysis.resume)
        .filter(Analysis.id == analysis_id, Resume.user_id == current_user.id)
        .first()
    )
    if analysis is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Analysis not found")
    return AnalysisRead.model_validate(analysis)

