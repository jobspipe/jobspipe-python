"""Typed response models for the JobsPipe API.

All models allow extra fields (``extra="allow"``) so that new fields added by
the API are preserved as attributes rather than dropped or raising — your code
keeps working across non-breaking API changes.
"""

from __future__ import annotations

from typing import List, Optional, Union

from pydantic import BaseModel, ConfigDict

__all__ = [
    "Job",
    "SearchMetadata",
    "JobSearchResponse",
    "TechnologySignal",
    "DetectedTechnology",
    "StackScanResponse",
]


class _Model(BaseModel):
    model_config = ConfigDict(extra="allow", populate_by_name=True)


class Job(_Model):
    """A single normalized job posting."""

    id: Union[str, int]
    job_title: str
    normalized_title: Optional[str] = None
    url: Optional[str] = None
    final_url: Optional[str] = None
    source_url: Optional[str] = None

    company: Optional[str] = None
    company_domain: Optional[str] = None
    company_object: Optional[dict] = None

    date_posted: Optional[str] = None
    discovered_at: Optional[str] = None
    closed_at: Optional[str] = None
    reposted: Optional[bool] = None
    date_reposted: Optional[str] = None
    has_blurred_data: Optional[bool] = None

    location: Optional[str] = None
    short_location: Optional[str] = None
    long_location: Optional[str] = None
    country: Optional[str] = None
    country_code: Optional[str] = None
    countries: List[str] = []
    country_codes: List[str] = []
    cities: List[str] = []
    continents: List[str] = []
    state_code: Optional[str] = None
    postal_code: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    remote: Optional[bool] = None
    hybrid: Optional[bool] = None

    salary_string: Optional[str] = None
    salary_currency: Optional[str] = None
    min_annual_salary: Optional[float] = None
    max_annual_salary: Optional[float] = None
    min_annual_salary_usd: Optional[float] = None
    max_annual_salary_usd: Optional[float] = None
    avg_annual_salary_usd: Optional[float] = None

    seniority: Optional[str] = None
    employment_statuses: List[str] = []
    easy_apply: Optional[bool] = None
    technology_slugs: List[str] = []
    keyword_slugs: List[str] = []
    hiring_team: List[object] = []
    description: Optional[str] = None
    matching_phrases: List[str] = []
    matching_words: List[str] = []


class SearchMetadata(_Model):
    """Pagination and counting metadata for a job search."""

    total_results: Optional[int] = None
    truncated_results: int = 0
    total_companies: Optional[int] = None
    truncated_companies: int = 0
    next_cursor: Optional[str] = None


class JobSearchResponse(_Model):
    """Result of :meth:`jobspipe.resources.jobs.JobsResource.search`."""

    metadata: SearchMetadata
    data: List[Job] = []


class TechnologySignal(_Model):
    """Why a technology was detected (the matched header, script, DOM node, ...)."""

    kind: str
    match: str


class DetectedTechnology(_Model):
    """A single technology detected on a scanned site."""

    slug: str
    name: str
    categories: List[str] = []
    confidence: float = 0
    version: Optional[str] = None
    signals: List[TechnologySignal] = []
    description: Optional[str] = None
    website: Optional[str] = None
    icon: Optional[str] = None
    pricing: List[str] = []
    saas: bool = False
    oss: bool = False


class StackScanResponse(_Model):
    """Result of :meth:`jobspipe.resources.stack.StackResource.scan`."""

    domain: str
    scanned_at: str
    http_status: int
    render_path: Optional[str] = None
    detected: List[DetectedTechnology] = []
