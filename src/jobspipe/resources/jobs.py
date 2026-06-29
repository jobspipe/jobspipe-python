from __future__ import annotations

from typing import TYPE_CHECKING, Any, AsyncIterator, Iterator, Optional, Sequence

from ..types import Job, JobSearchResponse

if TYPE_CHECKING:
    from .._client import AsyncJobspipe, Jobspipe

_PATH = "/v1/jobs/search"


def _build_body(
    *,
    limit: Optional[int],
    offset: Optional[int],
    page: Optional[int],
    include_total_results: Optional[bool],
    job_title_or: Optional[Sequence[str]],
    job_title_not: Optional[Sequence[str]],
    description_or: Optional[Sequence[str]],
    description_not: Optional[Sequence[str]],
    employment_type_or: Optional[Sequence[str]],
    source_or: Optional[Sequence[str]],
    job_country_code_or: Optional[Sequence[str]],
    job_country_code_not: Optional[Sequence[str]],
    posted_at_max_age_days: Optional[int],
    posted_at_gte: Optional[str],
    posted_at_lte: Optional[str],
    company_name_or: Optional[Sequence[str]],
    company_name_partial_match_or: Optional[Sequence[str]],
    job_seniority_or: Optional[Sequence[str]],
    remote: Optional[bool],
    job_id_or: Optional[Sequence[str]],
    job_ids: Optional[Sequence[str]],
    extra: dict,
) -> dict:
    body = {
        "limit": limit,
        "offset": offset,
        "page": page,
        "include_total_results": include_total_results,
        "job_title_or": job_title_or,
        "job_title_not": job_title_not,
        "description_or": description_or,
        "description_not": description_not,
        "employment_type_or": employment_type_or,
        "source_or": source_or,
        "job_country_code_or": job_country_code_or,
        "job_country_code_not": job_country_code_not,
        "posted_at_max_age_days": posted_at_max_age_days,
        "posted_at_gte": posted_at_gte,
        "posted_at_lte": posted_at_lte,
        "company_name_or": company_name_or,
        "company_name_partial_match_or": company_name_partial_match_or,
        "job_seniority_or": job_seniority_or,
        "remote": remote,
        "job_id_or": job_id_or,
        "job_ids": job_ids,
    }
    # None means "not given"; drop those. Then layer on forward-compatible extras.
    body = {k: v for k, v in body.items() if v is not None}
    body.update(extra)
    return body


class JobsResource:
    def __init__(self, client: "Jobspipe") -> None:
        self._client = client

    def search(
        self,
        *,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        page: Optional[int] = None,
        include_total_results: Optional[bool] = None,
        job_title_or: Optional[Sequence[str]] = None,
        job_title_not: Optional[Sequence[str]] = None,
        description_or: Optional[Sequence[str]] = None,
        description_not: Optional[Sequence[str]] = None,
        employment_type_or: Optional[Sequence[str]] = None,
        source_or: Optional[Sequence[str]] = None,
        job_country_code_or: Optional[Sequence[str]] = None,
        job_country_code_not: Optional[Sequence[str]] = None,
        posted_at_max_age_days: Optional[int] = None,
        posted_at_gte: Optional[str] = None,
        posted_at_lte: Optional[str] = None,
        company_name_or: Optional[Sequence[str]] = None,
        company_name_partial_match_or: Optional[Sequence[str]] = None,
        job_seniority_or: Optional[Sequence[str]] = None,
        remote: Optional[bool] = None,
        job_id_or: Optional[Sequence[str]] = None,
        job_ids: Optional[Sequence[str]] = None,
        **extra: Any,
    ) -> JobSearchResponse:
        """Search live job postings from 30+ sources, normalized into one schema.

        All filters are optional and combine with AND. ``*_or`` filters match any
        of the supplied values. Pass ``include_total_results=True`` to populate
        ``metadata.total_results`` (it is ``None`` otherwise, which is cheaper).

        Any keyword not listed here is forwarded verbatim, so new API filters work
        without upgrading the SDK.
        """
        body = _build_body(
            limit=limit, offset=offset, page=page,
            include_total_results=include_total_results,
            job_title_or=job_title_or, job_title_not=job_title_not,
            description_or=description_or, description_not=description_not,
            employment_type_or=employment_type_or, source_or=source_or,
            job_country_code_or=job_country_code_or, job_country_code_not=job_country_code_not,
            posted_at_max_age_days=posted_at_max_age_days,
            posted_at_gte=posted_at_gte, posted_at_lte=posted_at_lte,
            company_name_or=company_name_or,
            company_name_partial_match_or=company_name_partial_match_or,
            job_seniority_or=job_seniority_or, remote=remote,
            job_id_or=job_id_or, job_ids=job_ids, extra=extra,
        )
        data = self._client._request("POST", _PATH, body=body)
        return JobSearchResponse.model_validate(data)

    def iter(
        self,
        *,
        page_size: int = 100,
        max_results: Optional[int] = None,
        **filters: Any,
    ) -> Iterator[Job]:
        """Yield jobs one at a time, fetching pages on demand (offset pagination).

        Stops when the API reports no further pages (``next_cursor is None``) or
        once ``max_results`` jobs have been yielded. ``page_size`` is capped by
        your plan; ``limit``/``offset`` in ``filters`` are managed for you.
        """
        filters.pop("limit", None)
        offset = filters.pop("offset", 0) or 0
        yielded = 0
        while True:
            resp = self.search(limit=page_size, offset=offset, **filters)
            for job in resp.data:
                yield job
                yielded += 1
                if max_results is not None and yielded >= max_results:
                    return
            if not resp.data or resp.metadata.next_cursor is None:
                return
            offset += len(resp.data)


class AsyncJobsResource:
    def __init__(self, client: "AsyncJobspipe") -> None:
        self._client = client

    async def search(
        self,
        *,
        limit: Optional[int] = None,
        offset: Optional[int] = None,
        page: Optional[int] = None,
        include_total_results: Optional[bool] = None,
        job_title_or: Optional[Sequence[str]] = None,
        job_title_not: Optional[Sequence[str]] = None,
        description_or: Optional[Sequence[str]] = None,
        description_not: Optional[Sequence[str]] = None,
        employment_type_or: Optional[Sequence[str]] = None,
        source_or: Optional[Sequence[str]] = None,
        job_country_code_or: Optional[Sequence[str]] = None,
        job_country_code_not: Optional[Sequence[str]] = None,
        posted_at_max_age_days: Optional[int] = None,
        posted_at_gte: Optional[str] = None,
        posted_at_lte: Optional[str] = None,
        company_name_or: Optional[Sequence[str]] = None,
        company_name_partial_match_or: Optional[Sequence[str]] = None,
        job_seniority_or: Optional[Sequence[str]] = None,
        remote: Optional[bool] = None,
        job_id_or: Optional[Sequence[str]] = None,
        job_ids: Optional[Sequence[str]] = None,
        **extra: Any,
    ) -> JobSearchResponse:
        """Async version of :meth:`JobsResource.search`."""
        body = _build_body(
            limit=limit, offset=offset, page=page,
            include_total_results=include_total_results,
            job_title_or=job_title_or, job_title_not=job_title_not,
            description_or=description_or, description_not=description_not,
            employment_type_or=employment_type_or, source_or=source_or,
            job_country_code_or=job_country_code_or, job_country_code_not=job_country_code_not,
            posted_at_max_age_days=posted_at_max_age_days,
            posted_at_gte=posted_at_gte, posted_at_lte=posted_at_lte,
            company_name_or=company_name_or,
            company_name_partial_match_or=company_name_partial_match_or,
            job_seniority_or=job_seniority_or, remote=remote,
            job_id_or=job_id_or, job_ids=job_ids, extra=extra,
        )
        data = await self._client._request("POST", _PATH, body=body)
        return JobSearchResponse.model_validate(data)

    async def iter(
        self,
        *,
        page_size: int = 100,
        max_results: Optional[int] = None,
        **filters: Any,
    ) -> AsyncIterator[Job]:
        """Async version of :meth:`JobsResource.iter`."""
        filters.pop("limit", None)
        offset = filters.pop("offset", 0) or 0
        yielded = 0
        while True:
            resp = await self.search(limit=page_size, offset=offset, **filters)
            for job in resp.data:
                yield job
                yielded += 1
                if max_results is not None and yielded >= max_results:
                    return
            if not resp.data or resp.metadata.next_cursor is None:
                return
            offset += len(resp.data)
