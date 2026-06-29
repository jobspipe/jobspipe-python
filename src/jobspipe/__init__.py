"""JobsPipe Python SDK.

Every job posting, one API. Search millions of live jobs from 30+ sources
(LinkedIn, Y Combinator, company career pages, ...) normalized into one clean
schema, plus website tech-stack detection.

    from jobspipe import Jobspipe

    client = Jobspipe(api_key="jp_live_...")  # or set JOBSPIPE_API_KEY
    results = client.jobs.search(description_or=["python"], remote=True, limit=10)
    for job in results.data:
        print(job.job_title, "-", job.company)
"""

from __future__ import annotations

from ._client import AsyncJobspipe, Jobspipe
from ._exceptions import (
    APIConnectionError,
    APIError,
    APIStatusError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    InternalServerError,
    JobspipeError,
    NotFoundError,
    PaymentRequiredError,
    RateLimitError,
)
from ._version import __version__
from .types import (
    DetectedTechnology,
    Job,
    JobSearchResponse,
    SearchMetadata,
    StackScanResponse,
    TechnologySignal,
)

__all__ = [
    "__version__",
    # clients
    "Jobspipe",
    "AsyncJobspipe",
    # models
    "Job",
    "JobSearchResponse",
    "SearchMetadata",
    "StackScanResponse",
    "DetectedTechnology",
    "TechnologySignal",
    # errors
    "JobspipeError",
    "APIError",
    "APIConnectionError",
    "APITimeoutError",
    "APIStatusError",
    "BadRequestError",
    "AuthenticationError",
    "PaymentRequiredError",
    "NotFoundError",
    "RateLimitError",
    "InternalServerError",
]
