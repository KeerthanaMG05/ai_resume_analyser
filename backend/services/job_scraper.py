"""Utility helpers to fetch and sanitize job descriptions from public postings."""

from __future__ import annotations

import logging
import re
from typing import Dict, Iterable
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from bs4.element import Tag

logger = logging.getLogger(__name__)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def _clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "")
    return text.strip()


def _element_text(element: Tag | None) -> str:
    if element is None:
        return ""
    for tag in element(["script", "style", "noscript"]):
        tag.extract()
    lines = [line.strip() for line in element.get_text(separator="\n").splitlines()]
    filtered = [line for line in lines if line]
    return _clean_text("\n".join(filtered))


def _lookup_selectors(soup: BeautifulSoup, selectors: Iterable[str]) -> str:
    for selector in selectors:
        node = soup.select_one(selector)
        text = _element_text(node)
        if len(text) > 40:
            return text
    return ""


def _extract_title(soup: BeautifulSoup, domain: str) -> str:
    domain = domain.lower()
    selectors = ["h1", "h1.topcard__title", "h1.jobsearch-JobInfoHeader-title"]
    if "linkedin" in domain:
        selectors = ["h1.topcard__title", "h1[class*=job-title]", "h1"]
    elif "indeed" in domain:
        selectors = ["h1.jobsearch-JobInfoHeader-title", "h1"]
    elif "naukri" in domain:
        selectors = ["h1.jd-header-title", "h1"]
    title = _lookup_selectors(soup, selectors)
    return title or "Job Opportunity"


def _extract_description(soup: BeautifulSoup, domain: str) -> str:
    domain = domain.lower()
    base_selectors = [
        "section.show-more-less-html",
        "div.description__text",
        "div#jobDescriptionText",
        "div.jobsearch-jobDescriptionText",
        "div.jd-desc",
    ]
    if "linkedin" in domain:
        selectors = [
            "div.show-more-less-html",
            "section.description",
            "div.description__text",
        ] + base_selectors
    elif "indeed" in domain:
        selectors = ["div#jobDescriptionText", "div.jobsearch-jobDescriptionText"] + base_selectors
    elif "naukri" in domain:
        selectors = ["div.jd-desc", "div[class*=job-desc]", "div#jobDescription"] + base_selectors
    else:
        selectors = base_selectors

    text = _lookup_selectors(soup, selectors)
    if text:
        return text

    # Fallback: pick the longest paragraph block
    paragraphs = sorted(
        (_element_text(tag) for tag in soup.find_all(["p", "li", "div"])[:50]),
        key=lambda chunk: len(chunk),
        reverse=True,
    )
    for chunk in paragraphs:
        if len(chunk) > 100:
            return chunk
    return ""


def fetch_job_description(url: str) -> Dict[str, str]:
    """Fetch and sanitize a public job description page."""
    if not url:
        raise ValueError("A job description URL is required.")

    url_str = str(url)

    logger.info("Fetching job description from %s", url_str)
    try:
        response = requests.get(url_str, headers=HEADERS, timeout=15)
        response.raise_for_status()
    except requests.RequestException as exc:
        logger.error("Unable to fetch %s due to %s", url_str, exc)
        raise ValueError("Unable to fetch job description from the provided URL.") from exc

    soup = BeautifulSoup(response.text, "html.parser")
    domain = urlparse(url_str).netloc

    description = _extract_description(soup, domain)
    if not description:
        raise ValueError("Job description not found on the provided page.")

    title = _extract_title(soup, domain)
    payload = {"title": title, "description": description}
    logger.debug("Scraped job description payload: %s", payload)
    return payload



