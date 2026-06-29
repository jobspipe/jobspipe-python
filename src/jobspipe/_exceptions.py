from __future__ import annotations

from typing import Any, Optional

import httpx

__all__ = [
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


class JobspipeError(Exception):
    """Base class for every error raised by this library."""


class APIError(JobspipeError):
    """Base class for errors that occur while talking to the API."""

    message: str

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class APIConnectionError(APIError):
    """The request could not reach the API (DNS, TLS, connection reset, ...)."""

    def __init__(self, message: str = "Connection error.") -> None:
        super().__init__(message)


class APITimeoutError(APIConnectionError):
    """The request timed out before the API responded."""

    def __init__(self, message: str = "Request timed out.") -> None:
        super().__init__(message)


class APIStatusError(APIError):
    """The API returned a non-2xx status code.

    Attributes:
        status_code: HTTP status code returned by the API.
        request_id: Value of the ``x-request-id`` response header, if present.
            Quote this when contacting support.
        body: Parsed JSON error body, or ``None`` if it was not JSON.
        response: The raw :class:`httpx.Response`.
    """

    status_code: int
    request_id: Optional[str]
    body: Any
    response: httpx.Response

    def __init__(self, message: str, *, response: httpx.Response, body: Any = None) -> None:
        super().__init__(message)
        self.response = response
        self.status_code = response.status_code
        self.request_id = response.headers.get("x-request-id")
        self.body = body


class BadRequestError(APIStatusError):
    """400 - the request was malformed (e.g. an invalid domain)."""


class AuthenticationError(APIStatusError):
    """401 - the API key is missing or invalid."""


class PaymentRequiredError(APIStatusError):
    """402 - your monthly quota has been exceeded."""


class NotFoundError(APIStatusError):
    """404 - the resource was not found."""


class RateLimitError(APIStatusError):
    """429 - too many requests; slow down."""

    @property
    def retry_after(self) -> Optional[float]:
        """Seconds to wait before retrying, from the ``Retry-After`` header."""
        value = self.response.headers.get("retry-after")
        if value is None:
            return None
        try:
            return float(value)
        except ValueError:
            return None


class InternalServerError(APIStatusError):
    """5xx - the API failed to handle the request (includes 502/504 timeouts)."""


def status_error_from_response(response: httpx.Response) -> APIStatusError:
    """Map an HTTP response onto the most specific :class:`APIStatusError`."""
    body: Any = None
    message = ""
    try:
        body = response.json()
        if isinstance(body, dict):
            message = body.get("error") or body.get("message") or ""
    except Exception:
        pass
    if not message:
        message = response.text.strip() or f"HTTP {response.status_code}"

    status = response.status_code
    cls = {
        400: BadRequestError,
        401: AuthenticationError,
        402: PaymentRequiredError,
        404: NotFoundError,
        429: RateLimitError,
    }.get(status)
    if cls is None:
        cls = InternalServerError if status >= 500 else APIStatusError
    return cls(message, response=response, body=body)
