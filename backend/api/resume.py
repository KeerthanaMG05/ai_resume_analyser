"""Resume upload and metadata endpoints."""

from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from core.database import get_db
from core.security import get_current_user
from models.resume_model import ParsedResume, Resume, ResumeRead, ResumeUploadResponse
from models.user_model import User
from services import parser_service
from utils import s3_utils


router = APIRouter()


@router.post("/upload", response_model=ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    version: str = Form("1.0"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeUploadResponse:
    if file.content_type not in {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Unsupported file type")

    file_bytes = await file.read()
    parsed = parser_service.parse_resume(file_bytes, file.filename)

    s3_key = f"resumes/{current_user.id}/{uuid4()}{Path(file.filename).suffix}"
    try:
        s3_utils.upload_file(s3_key, file_bytes, file.content_type)
    except Exception:
        s3_key = f"mock://{s3_key}"

    resume = Resume(
        user_id=current_user.id,
        file_path=s3_key,
        version=version,
        resume_text=parsed.get("text"),
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    parsed_payload = ParsedResume(
        **{key: parsed.get(key) for key in ParsedResume.model_fields}
    )

    return ResumeUploadResponse(resume=ResumeRead.model_validate(resume), parsed_summary=parsed_payload)


@router.get("/{resume_id}", response_model=ResumeRead)
async def get_resume(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ResumeRead:
    resume = (
        db.query(Resume)
        .filter(Resume.id == resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if resume is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Resume not found")
    return ResumeRead.model_validate(resume)

