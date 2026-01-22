"""Natural language processing utilities for skill extraction and embeddings."""

from __future__ import annotations

import logging
from functools import lru_cache
from typing import Dict, Iterable, List, Sequence, Set

import spacy
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

SKILL_CATEGORY_KEYWORDS: Dict[str, Sequence[str]] = {
    "Programming": ("python", "java", "javascript", "typescript", "c++", "c#", "golang", "ruby"),
    "Data": ("sql", "etl", "pandas", "numpy", "data", "ml", "analytics", "warehouse"),
    "Cloud": ("aws", "azure", "gcp", "kubernetes", "docker", "terraform"),
    "Product": ("roadmap", "stakeholder", "prioritize", "sprint", "scrum"),
    "Soft Skills": ("communication", "leadership", "collaboration", "mentoring", "presentation"),
}

HR_QUESTION_TEMPLATES = [
    "Tell me about a time you overcame a difficult stakeholder conversation.",
    "What motivates you when projects become ambiguous or unstructured?",
    "Describe a situation where you had to learn a new skill quickly.",
    "How do you prioritize competing requests from multiple teams?",
    "Share an example of leading without official authority.",
]


@lru_cache(maxsize=1)
def get_spacy_model() -> spacy.language.Language:
    try:
        return spacy.load("en_core_web_sm")
    except OSError as exc:  # pragma: no cover - requires external model
        error_msg = (
            "spaCy language model 'en_core_web_sm' is not installed. "
            "Please run: python -m spacy download en_core_web_sm"
        )
        logger.error(error_msg)
        raise RuntimeError(error_msg) from exc


@lru_cache(maxsize=1)
def get_sentence_transformer() -> SentenceTransformer:
    return SentenceTransformer("all-MiniLM-L6-v2")


def _collect_skill_candidates(text: str) -> Set[str]:
    doc = get_spacy_model()(text)
    noun_chunks = {chunk.text.strip().lower() for chunk in doc.noun_chunks if len(chunk.text.strip()) > 2}
    ents = {ent.text.strip().lower() for ent in doc.ents if ent.label_ in {"ORG", "PRODUCT", "NORP", "FAC"}}
    tokens = {token.lemma_.lower() for token in doc if token.pos_ in {"NOUN", "PROPN"} and len(token) > 2}
    return {candidate for candidate in noun_chunks.union(ents).union(tokens) if not candidate.isdigit()}


def _categorize_skill(skill: str) -> str:
    for category, keywords in SKILL_CATEGORY_KEYWORDS.items():
        if any(keyword in skill for keyword in keywords):
            return category
    return "General"


def _build_skill_categories(matching_skills: Sequence[str], missing_skills: Sequence[str]) -> List[Dict[str, int]]:
    counter: Dict[str, Dict[str, int]] = {}
    for skill in matching_skills:
        category = _categorize_skill(skill)
        counter.setdefault(category, {"category": category, "matched": 0, "missing": 0})
        counter[category]["matched"] += 1
    for skill in missing_skills:
        category = _categorize_skill(skill)
        counter.setdefault(category, {"category": category, "matched": 0, "missing": 0})
        counter[category]["missing"] += 1

    if not counter:
        counter["General"] = {"category": "General", "matched": 0, "missing": 0}

    return sorted(counter.values(), key=lambda item: item["category"])


def analyze_resume(resume_text: str, job_description: str) -> Dict[str, object]:
    if not resume_text:
        raise ValueError("resume_text is required for analysis")
    if not job_description:
        raise ValueError("job_description is required for analysis")

    resume_candidates = _collect_skill_candidates(resume_text)
    job_candidates = _collect_skill_candidates(job_description)

    matching_skills = sorted(resume_candidates.intersection(job_candidates))
    missing_skills = sorted(job_candidates.difference(resume_candidates))

    embedder = get_sentence_transformer()
    resume_vec, job_vec = embedder.encode([resume_text, job_description])
    similarity = cosine_similarity([resume_vec], [job_vec])[0][0]

    similarity_score = float(max(min(similarity, 1.0), -1.0) * 100)
    skill_score = (len(matching_skills) / max(len(job_candidates), 1)) * 100

    gap_details = {
        "critical": missing_skills[:3],
        "important": missing_skills[3:6],
        "nice_to_have": missing_skills[6:9],
    }

    skill_categories = _build_skill_categories(matching_skills, missing_skills)

    result = {
        "overall_score": round(similarity_score, 2),
        "skill_score": round(skill_score, 2),
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "gap_details": gap_details,
        "similarity_score": round(similarity_score, 2),
        "skill_categories": skill_categories,
    }

    logger.debug("Analysis result: %s", result)
    return result


def _dedupe_preserve_order(items: Iterable[str]) -> List[str]:
    seen = set()
    ordered = []
    for item in items:
        if item and item not in seen:
            ordered.append(item)
            seen.add(item)
    return ordered


def _extract_role_topics(job_description: str) -> List[str]:
    lines = [line.strip() for line in job_description.splitlines() if len(line.strip()) > 35]
    if not lines:
        sentences = [sentence.strip() for sentence in job_description.split(".") if len(sentence.strip()) > 35]
        lines = sentences
    return lines[:6]


def generate_interview_questions(resume_text: str, job_description: str) -> Dict[str, List[str]]:
    if not resume_text:
        raise ValueError("resume_text is required to generate questions")
    if not job_description:
        raise ValueError("job_description is required to generate questions")

    resume_skills = _collect_skill_candidates(resume_text)
    job_skills = _collect_skill_candidates(job_description)
    overlapping = [skill for skill in job_skills if skill in resume_skills]
    missing = [skill for skill in job_skills if skill not in resume_skills]
    role_topics = _extract_role_topics(job_description)

    technical_questions = [
        f"Walk me through a project where you applied {skill}."
        for skill in overlapping[:5]
    ]
    technical_questions.extend(
        f"What is your approach to speeding up workflows involving {skill}?"
        for skill in missing[:3]
    )

    if not technical_questions:
        technical_questions.append(
            "Explain how you stay current with emerging technologies relevant to this role."
        )

    hr_questions = HR_QUESTION_TEMPLATES.copy()

    role_specific_questions = [
        f"How would you approach {topic.lower()} in your first 90 days?"
        for topic in role_topics[:4]
    ]
    role_specific_questions.extend(
        f"Which metrics would you watch to ensure success when handling {skill} workstreams?"
        for skill in overlapping[:3]
    )

    return {
        "technical": _dedupe_preserve_order(technical_questions)[:8],
        "hr": _dedupe_preserve_order(hr_questions)[:6],
        "role_specific": _dedupe_preserve_order(role_specific_questions)[:6],
    }

