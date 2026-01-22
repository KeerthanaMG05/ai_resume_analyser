"""Report generation endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import StreamingResponse

from core.security import get_current_user
from services import report_service


router = APIRouter()


@router.get("/{analysis_id}")
async def get_report(analysis_id: int, current_user=Depends(get_current_user)) -> dict:
    # TODO: Fetch from database. Returning placeholder content.
    return {
        "analysis_id": analysis_id,
        "overall_score": 78.0,
        "matching_skills": ["Python", "Machine Learning"],
        "missing_skills": {"critical": ["Kubernetes"]},
    }


@router.post("/{analysis_id}/export")
async def export_report(analysis_id: int, current_user=Depends(get_current_user)) -> StreamingResponse:
    # Placeholder report data.
    report_payload = report_service.build_report_payload(
        {
            "overall_score": 78.0,
            "score_breakdown": {
                "technical_skills": 82.0,
                "experience": 85.0,
                "education": 90.0,
                "soft_skills": 60.0,
                "certifications": 70.0,
            },
            "matching_skills": ["Python", "Machine Learning"],
            "missing_skills": ["Kubernetes", "Apache Spark"],
        }
    )

    pdf_bytes = report_service.generate_pdf_report(report_payload)
    if not pdf_bytes:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Failed to generate report")

    return StreamingResponse(iter([pdf_bytes]), media_type="application/pdf")


