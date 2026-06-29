from __future__ import annotations

import asyncio
import os
import platform
import random
import time
from typing import Any, Mapping, Optional

import httpx

from ._exceptions import (
    APIConnectionError,
    APITimeoutError,
    status_error_from_response,
)
from ._version import __version__
from .resources.jobs import AsyncJobsResource, JobsResource
from .resources.stack import AsyncStackResource, StackResource

__all__ = ["Jobspipe", "AsyncJobspipe", "DEFAULT_BASE_URL"]

DEFAULT_BASE_URL = "https://api.jobspipe.dev"
DEFAULT_TIMEOUT = httpx.Timeout(60.0, connect=10.0)
DEFAULT_MAX_RETRIES = 2

# Statuses worth retrying: transient overload / gateway / rate-limit.
_RETRY_STATUSES = frozenset({408, 409, 429, 500, 502, 503, 504})
_MAX_RETRY_DELAY = 8.0


class _BaseClient:
    def __init__(
        self,
        *,
        api_key: Optional[str],
        base_url: Optional[str],
        max_retries: int,
        default_headers: Optional[Mapping[str, str]],
    ) -> None:
        if api_key is None:
            api_key = os.environ.get("JOBSPIPE_API_KEY")
        if not api_key:
            raise TypeError(
                "No API key provided. Pass api_key=... or set the JOBSPIPE_API_KEY "
                "environment variable. Get a key at https://jobspipe.dev."
            )
        self.api_key = api_key

        if base_url is None:
            base_url = os.environ.get("JOBSPIPE_BASE_URL") or DEFAULT_BASE_URL
        self.base_url = base_url.rstrip("/")

        if max_retries < 0:
            raise ValueError("max_retries cannot be negative")
        self.max_retries = max_retries
        self._extra_headers = dict(default_headers or {})

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": f"jobspipe-python/{__version__} (python {platform.python_version()})",
            **self._extra_headers,
        }

    def _request_kwargs(self, method: str, path: str, body: Optional[dict]) -> dict:
        kwargs: dict = {"method": method, "url": path, "headers": self._headers()}
        if body is not None:
            kwargs["json"] = body
        return kwargs

    def _retry_delay(self, attempt: int, response: Optional[httpx.Response]) -> float:
        # Honor a server-provided Retry-After (seconds) when present.
        if response is not None:
            retry_after = response.headers.get("retry-after")
            if retry_after:
                try:
                    return min(float(retry_after), _MAX_RETRY_DELAY)
                except ValueError:
                    pass
        # Exponential backoff with light jitter to avoid thundering herds.
        delay = min(0.5 * (2**attempt), _MAX_RETRY_DELAY)
        return delay * (1 + random.random() * 0.25)


class Jobspipe(_BaseClient):
    """Synchronous client for the JobsPipe API.

    Example:
        >>> from jobspipe import Jobspipe
        >>> client = Jobspipe(api_key="jp_live_...")
        >>> client.jobs.search(description_or=["python"], remote=True, limit=10)

    The API key is read from ``api_key`` or the ``JOBSPIPE_API_KEY`` environment
    variable. The client is safe to reuse across many requests; call
    :meth:`close` (or use it as a context manager) when done.
    """

    jobs: JobsResource
    stack: StackResource

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: Optional[Mapping[str, str]] = None,
        http_client: Optional[httpx.Client] = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            max_retries=max_retries,
            default_headers=default_headers,
        )
        self._http = http_client or httpx.Client(base_url=self.base_url, timeout=timeout)
        self.jobs = JobsResource(self)
        self.stack = StackResource(self)

    def _request(self, method: str, path: str, *, body: Optional[dict] = None) -> Any:
        kwargs = self._request_kwargs(method, path, body)
        for attempt in range(self.max_retries + 1):
            try:
                response = self._http.request(**kwargs)
            except httpx.TimeoutException as exc:
                if attempt < self.max_retries:
                    time.sleep(self._retry_delay(attempt, None))
                    continue
                raise APITimeoutError() from exc
            except httpx.HTTPError as exc:
                if attempt < self.max_retries:
                    time.sleep(self._retry_delay(attempt, None))
                    continue
                raise APIConnectionError(f"Connection error: {exc}") from exc

            if response.status_code < 300:
                return response.json()
            if response.status_code in _RETRY_STATUSES and attempt < self.max_retries:
                time.sleep(self._retry_delay(attempt, response))
                continue
            raise status_error_from_response(response)
        raise RuntimeError("unreachable")  # pragma: no cover

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "Jobspipe":
        return self

    def __exit__(self, *exc: object) -> None:
        self.close()


class AsyncJobspipe(_BaseClient):
    """Asynchronous client for the JobsPipe API.

    Example:
        >>> import asyncio
        >>> from jobspipe import AsyncJobspipe
        >>> async def main():
        ...     async with AsyncJobspipe() as client:
        ...         return await client.jobs.search(remote=True, limit=10)
        >>> asyncio.run(main())
    """

    jobs: AsyncJobsResource
    stack: AsyncStackResource

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: httpx.Timeout = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: Optional[Mapping[str, str]] = None,
        http_client: Optional[httpx.AsyncClient] = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            max_retries=max_retries,
            default_headers=default_headers,
        )
        self._http = http_client or httpx.AsyncClient(base_url=self.base_url, timeout=timeout)
        self.jobs = AsyncJobsResource(self)
        self.stack = AsyncStackResource(self)

    async def _request(self, method: str, path: str, *, body: Optional[dict] = None) -> Any:
        kwargs = self._request_kwargs(method, path, body)
        for attempt in range(self.max_retries + 1):
            try:
                response = await self._http.request(**kwargs)
            except httpx.TimeoutException as exc:
                if attempt < self.max_retries:
                    await asyncio.sleep(self._retry_delay(attempt, None))
                    continue
                raise APITimeoutError() from exc
            except httpx.HTTPError as exc:
                if attempt < self.max_retries:
                    await asyncio.sleep(self._retry_delay(attempt, None))
                    continue
                raise APIConnectionError(f"Connection error: {exc}") from exc

            if response.status_code < 300:
                return response.json()
            if response.status_code in _RETRY_STATUSES and attempt < self.max_retries:
                await asyncio.sleep(self._retry_delay(attempt, response))
                continue
            raise status_error_from_response(response)
        raise RuntimeError("unreachable")  # pragma: no cover

    async def aclose(self) -> None:
        await self._http.aclose()

    async def __aenter__(self) -> "AsyncJobspipe":
        return self

    async def __aexit__(self, *exc: object) -> None:
        await self.aclose()
