"""Matching algorithms for comparing candidates to job descriptions."""

from typing import Dict, List

from services import nlp_service


WEIGHTS = {
    "technical_skills": 0.40,
    "experience": 0.25,
    "education": 0.15,
    "soft_skills": 0.10,
    "certifications": 0.10,
}


def calculate_match_score(candidate_profile: Dict[str, List[str]], job_requirements: Dict[str, List[str]]) -> Dict[str, float | List[str]]:
    candidate_skills = candidate_profile.get("skills", [])
    job_skills = job_requirements.get("skills", [])
    skill_score, matching_skills = nlp_service.compute_similarity(candidate_skills, job_skills)

    score_breakdown = {
        "technical_skills": skill_score,
        "experience": 0.5,
        "education": 0.5,
        "soft_skills": 0.4,
        "certifications": 0.3,
    }

    overall_score = sum(WEIGHTS[key] * score_breakdown[key] for key in WEIGHTS)

    missing_skills = [skill for skill in job_skills if skill.lower() not in {s.lower() for s in matching_skills}]

    return {
        "overall_score": round(overall_score * 100, 2),
        "score_breakdown": {k: round(v * 100, 2) for k, v in score_breakdown.items()},
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
    }


