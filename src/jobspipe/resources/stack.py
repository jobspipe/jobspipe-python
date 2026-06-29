from __future__ import annotations

from typing import TYPE_CHECKING, Optional

from ..types import StackScanResponse

if TYPE_CHECKING:
    from .._client import AsyncJobspipe, Jobspipe

_PATH = "/v1/stack/scan"


class StackResource:
    def __init__(self, client: "Jobspipe") -> None:
        self._client = client

    def scan(self, domain: str, *, mode: Optional[str] = None) -> StackScanResponse:
        """Detect the technologies a website serves (frameworks, analytics, CDNs, ...).

        Args:
            domain: Domain to scan, e.g. ``"stripe.com"``. URLs and ``www.`` are
                normalized server-side. Results are cached for 14 days.
            mode: Scan strategy - ``"auto"`` (default), ``"html"`` (fast HTTP
                fetch only) or ``"render"`` (force a headless render).
        """
        body = {"domain": domain}
        if mode is not None:
            body["mode"] = mode
        data = self._client._request("POST", _PATH, body=body)
        return StackScanResponse.model_validate(data)


class AsyncStackResource:
    def __init__(self, client: "AsyncJobspipe") -> None:
        self._client = client

    async def scan(self, domain: str, *, mode: Optional[str] = None) -> StackScanResponse:
        """Async version of :meth:`StackResource.scan`."""
        body = {"domain": domain}
        if mode is not None:
            body["mode"] = mode
        data = await self._client._request("POST", _PATH, body=body)
        return StackScanResponse.model_validate(data)
