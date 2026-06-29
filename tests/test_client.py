"""Unit tests for the JobsPipe SDK. HTTP is mocked with respx — no network."""

from __future__ import annotations

import json

import httpx
import pytest
import respx

from jobspipe import (
    AsyncJobspipe,
    AuthenticationError,
    Jobspipe,
    PaymentRequiredError,
    RateLimitError,
)

BASE = "https://api.test"
SEARCH = f"{BASE}/v1/jobs/search"
SCAN = f"{BASE}/v1/stack/scan"

SEARCH_BODY = {
    "metadata": {
        "total_results": 2,
        "truncated_results": 1,
        "total_companies": None,
        "truncated_companies": 1,
        "next_cursor": "abc",
    },
    "data": [{"id": "1", "job_title": "Python Engineer", "company": "Acme", "remote": True}],
}

SCAN_BODY = {
    "domain": "stripe.com",
    "scanned_at": "2026-06-29T12:00:00Z",
    "http_status": 200,
    "render_path": "curl_cffi",
    "detected": [
        {
            "slug": "react",
            "name": "React",
            "categories": ["JavaScript frameworks"],
            "confidence": 100,
            "version": None,
            "signals": [{"kind": "script", "match": "react-dom"}],
            "description": "A JS library.",
            "website": "https://react.dev",
            "icon": "react.svg",
            "pricing": [],
            "saas": False,
            "oss": True,
        }
    ],
}


def client() -> Jobspipe:
    return Jobspipe(api_key="jp_live_test", base_url=BASE)


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.delenv("JOBSPIPE_API_KEY", raising=False)
    with pytest.raises(TypeError):
        Jobspipe()


@respx.mock
def test_search_builds_body_and_parses():
    route = respx.post(SEARCH).mock(return_value=httpx.Response(200, json=SEARCH_BODY))
    resp = client().jobs.search(
        description_or=["python"],
        remote=False,          # False is meaningful: must be sent, not dropped
        limit=25,
        unknown_filter="x",     # forwarded verbatim for forward-compat
    )
    sent = json.loads(route.calls.last.request.content)
    assert sent == {"description_or": ["python"], "remote": False, "limit": 25, "unknown_filter": "x"}
    assert resp.metadata.total_results == 2
    assert resp.data[0].job_title == "Python Engineer"
    assert resp.data[0].remote is True


@respx.mock
def test_auth_header_set():
    route = respx.post(SEARCH).mock(return_value=httpx.Response(200, json=SEARCH_BODY))
    client().jobs.search(limit=1)
    assert route.calls.last.request.headers["authorization"] == "Bearer jp_live_test"


@respx.mock
def test_stack_scan():
    route = respx.post(SCAN).mock(return_value=httpx.Response(200, json=SCAN_BODY))
    resp = client().stack.scan("stripe.com", mode="render")
    assert json.loads(route.calls.last.request.content) == {"domain": "stripe.com", "mode": "render"}
    assert resp.detected[0].name == "React"
    assert resp.detected[0].signals[0].match == "react-dom"


@respx.mock
def test_error_mapping():
    respx.post(SEARCH).mock(return_value=httpx.Response(401, json={"error": "Invalid API key"}))
    with pytest.raises(AuthenticationError) as exc:
        client().jobs.search(limit=1)
    assert exc.value.status_code == 401
    assert exc.value.message == "Invalid API key"

    respx.post(SEARCH).mock(return_value=httpx.Response(402, json={"error": "quota"}))
    with pytest.raises(PaymentRequiredError):
        client().jobs.search(limit=1)


@respx.mock
def test_rate_limit_retry_after():
    respx.post(SEARCH).mock(
        return_value=httpx.Response(429, headers={"retry-after": "12"}, json={"error": "slow down"})
    )
    c = Jobspipe(api_key="k", base_url=BASE, max_retries=0)  # don't retry, just inspect
    with pytest.raises(RateLimitError) as exc:
        c.jobs.search(limit=1)
    assert exc.value.retry_after == 12.0


@respx.mock
def test_retries_then_succeeds(monkeypatch):
    monkeypatch.setattr("jobspipe._client.time.sleep", lambda _s: None)
    respx.post(SEARCH).mock(
        side_effect=[
            httpx.Response(503, json={"error": "overloaded"}),
            httpx.Response(200, json=SEARCH_BODY),
        ]
    )
    resp = client().jobs.search(limit=1)
    assert resp.data[0].company == "Acme"


@respx.mock
def test_iter_paginates_and_stops_on_null_cursor():
    page1 = {
        "metadata": {**SEARCH_BODY["metadata"], "next_cursor": "p2"},
        "data": [{"id": "1", "job_title": "A"}, {"id": "2", "job_title": "B"}],
    }
    page2 = {
        "metadata": {**SEARCH_BODY["metadata"], "next_cursor": None},
        "data": [{"id": "3", "job_title": "C"}],
    }
    respx.post(SEARCH).mock(side_effect=[httpx.Response(200, json=page1), httpx.Response(200, json=page2)])
    titles = [j.job_title for j in client().jobs.iter(page_size=2)]
    assert titles == ["A", "B", "C"]


@respx.mock
def test_iter_respects_max_results():
    page = {
        "metadata": {**SEARCH_BODY["metadata"], "next_cursor": "more"},
        "data": [{"id": str(i), "job_title": str(i)} for i in range(5)],
    }
    respx.post(SEARCH).mock(return_value=httpx.Response(200, json=page))
    got = list(client().jobs.iter(page_size=5, max_results=3))
    assert len(got) == 3


@respx.mock
async def test_async_search():
    respx.post(SEARCH).mock(return_value=httpx.Response(200, json=SEARCH_BODY))
    async with AsyncJobspipe(api_key="k", base_url=BASE) as c:
        resp = await c.jobs.search(remote=True, limit=1)
    assert resp.data[0].job_title == "Python Engineer"
