import time
import asyncio
import httpx
from typing import Any, Dict, Optional, List


async def _fetch_one_async(client: httpx.AsyncClient, url: str, timeout_s:float, sla_ms: int, max_chars: int = 2000) -> Dict[str, Any]:

    """
    Single async GET with timing and SLA check.
    Returns a dict with url, status, elapsed_ms, under_sla, error, and snippet.
    """
    start = time.perf_counter()
    status_code: Optional[int] = None
    text_snippet: str = ""
    error: Optional[str] = None

    try:
        resp = await client.get(url, timeout=timeout_s)
        status_code = resp.status_code
        if resp.text is not None:
            text_snippet = resp.text[:max_chars]
    except Exception as ex:
        error = str(ex)

    elapsed = int((time.perf_counter() - start) * 1000)

    result: Dict[str, Any] = {
        "url": url,
        "status_code": status_code,
        "elapsed_ms": elapsed,
        "under_sla": (elapsed <= sla_ms),
        "error": error,
        "text_snippet": text_snippet,
    }
    return result


async def fetch_many_async(
    urls: List[str],
    timeout_s: float,
    sla_ms: int,
    max_concurrency: int = 10,
    http2: bool = True,
    max_chars: int = 2000
) -> List[Dict[str, Any]]:
    """
    Fetch many URLs concurrently using a shared AsyncClient and a semaphore.
    Always returns one result dict per URL, in the same order as input.
    """
    results: List[Dict[str, Any]] = []

    # Cap total open connections so we don't overwhelm the system or endpoints
    limits = httpx.Limits(
        max_connections=max_concurrency,
        max_keepalive_connections=max_concurrency
    )

    async with httpx.AsyncClient(
        follow_redirects=True,
        timeout=timeout_s,
        http2=http2,
        limits=limits
    ) as client:
        sem = asyncio.Semaphore(max_concurrency)
        tasks: List["asyncio.Task[Dict[str, Any]]"] = []

        async def _bound_fetch(u: str) -> Dict[str, Any]:
            async with sem:
                return await _fetch_one_async(
                    client=client,
                    url=u,
                    timeout_s=timeout_s,
                    sla_ms=sla_ms,
                    max_chars=max_chars
                )

        # Create tasks in the same order as input URLs
        for u in urls:
            task = asyncio.create_task(_bound_fetch(u))
            tasks.append(task)

        # Gather preserves order of the tasks list
        gathered = await asyncio.gather(*tasks, return_exceptions=False)

        # Copy into results list (already ordered)
        for item in gathered:
            results.append(item)

    return results
