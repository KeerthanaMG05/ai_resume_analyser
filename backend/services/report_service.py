"""Report generation utilities."""

from typing import Any, Dict, List


def build_report_payload(analysis_results: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "title": "Resume Analysis Report",
        "overall_score": analysis_results.get("overall_score"),
        "score_breakdown": analysis_results.get("score_breakdown", {}),
        "matching_skills": analysis_results.get("matching_skills", []),
        "missing_skills": analysis_results.get("missing_skills", []),
        "recommendations": analysis_results.get(
            "recommendations",
            [
                "Complete Kubernetes fundamentals",
                "Brush up on Apache Spark",
                "Explore MLOps best practices",
            ],
        ),
    }


def generate_pdf_report(report_payload: Dict[str, Any]) -> bytes:
    content_lines: List[str] = [
        report_payload["title"],
        f"Overall Score: {report_payload.get('overall_score', 0)}%",
        "",
        "Matching Skills:",
    ]
    content_lines.extend(report_payload.get("matching_skills", []))
    content_lines.append("")
    content_lines.append("Missing Skills:")
    content_lines.extend(report_payload.get("missing_skills", []))

    return "\n".join(content_lines).encode("utf-8")


