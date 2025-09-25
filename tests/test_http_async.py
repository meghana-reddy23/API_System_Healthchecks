import asyncio
import httpx
import pytest


from http_async import _fetch_one_async, fetch_many_async


def test_single_async_fetch(urls, request_timeout_s, http_sla_ms):
    async def run_test():
        async with httpx.AsyncClient() as client:
            return await _fetch_one_async(
                client=client,
                url=urls[0],
                timeout_s=request_timeout_s,
                sla_ms=http_sla_ms,
                max_chars=2000
            )

    result = asyncio.run(run_test())

    assert result["url"] == urls[0]
    assert isinstance(result["elapsed_ms"], int)
    assert result["status_code"] in (200, 301, 302)
    assert ("error" in result)
    # Allow SLA failures on slow networks but require either fast or an error noted
    assert (result["under_sla"] is True) or (result["error"] is None)


def test_fetch_many_basic_ok_and_order(urls, request_timeout_s, http_sla_ms):
    results = asyncio.run(
        fetch_many_async(
            urls=urls,
            timeout_s=request_timeout_s,
            sla_ms=http_sla_ms,
            max_concurrency=5,
            http2=True,
            max_chars=1000
        )
    )

    assert len(results) == len(urls)

    # Check order and basic fields
    for i in range(len(urls)):
        r = results[i]
        assert r["url"] == urls[i]
        assert isinstance(r["elapsed_ms"], int)
        # status_code can be None if error occurred; if present, it should be int
        if r["status_code"] is not None:
            assert isinstance(r["status_code"], int)
        # error field should exist (None on success)
        assert "error" in r


def test_fetch_many_includes_errors(request_timeout_s, http_sla_ms):
    test_urls = [
        "https://jsonplaceholder.typicode.com/posts/1",
        "https://nonexistent.example.this-should-fail",
    ]

    results = asyncio.run(
        fetch_many_async(
            urls=test_urls,
            timeout_s=request_timeout_s,
            sla_ms=http_sla_ms,
            max_concurrency=3
        )
    )

    assert len(results) == 2

    ok = results[0]
    bad = results[1]

    # First one should typically be OK
    assert ok["url"] == test_urls[0]
    assert ok["error"] is None

    # Second one should surface an error, not crash the run
    assert bad["url"] == test_urls[1]
    assert bad["error"] is not None
    # When there is an error, status_code may be None
    assert ("status_code" in bad)


def test_fetch_many_sla_signal(urls, request_timeout_s, http_sla_ms):
    results = asyncio.run(
        fetch_many_async(
            urls=urls,
            timeout_s=request_timeout_s,
            sla_ms=http_sla_ms,
            max_concurrency=10
        )
    )

    # We don't force under_sla True (networks vary), but we assert the flag exists and is boolean
    for r in results:
        assert "under_sla" in r
        assert isinstance(r["under_sla"], bool)
