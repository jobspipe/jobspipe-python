"""Optional live smoke test. Skipped unless JOBSPIPE_API_KEY is set.

    JOBSPIPE_API_KEY=jp_live_... pytest tests/test_live.py
"""

from __future__ import annotations

import os

import pytest

from jobspipe import Jobspipe

pytestmark = pytest.mark.skipif(
    not os.environ.get("JOBSPIPE_API_KEY"),
    reason="JOBSPIPE_API_KEY not set; skipping live API test",
)


def test_live_search():
    client = Jobspipe()
    resp = client.jobs.search(remote=True, limit=2, include_total_results=True)
    assert resp.metadata.total_results is not None
    assert len(resp.data) <= 2
    for job in resp.data:
        assert job.job_title


def test_live_stack_scan():
    client = Jobspipe()
    resp = client.stack.scan("stripe.com")
    assert resp.domain
    assert isinstance(resp.detected, list)
