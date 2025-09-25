import time
from typing import Tuple, Dict, List
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests



def fetch_url(url,timeout_s)-> Tuple[str,int,str,float]:
    """
        Perform a GET request; return (url, status_code, text, elapsed_sec).
        - Uses a per-call timeout so tests never hang.
        - Returns elapsed seconds so tests can enforce an SLA.
    """

    start=time.time()
    try:
        resp = requests.get(url,timeout=timeout_s)
        elapsed = time.time() - start
        return resp.url, resp.status_code, resp.text, elapsed
    except requests.exceptions.Timeout:
        elapsed = time.time() - start
        return url,0,"TIMEOUT",elapsed

def fetch_many_threaded(urls:List[str],max_workers:int,timeout_s:float) -> List[Tuple[str, int, str, float]]:
    """
    Fetch multiple URLs concurrently using a ThreadPoolExecutor.
    Returns a list of (url, status, text, elapsed) in the SAME ORDER as 'urls'.

    - Submit all tasks first so the pool can schedule them immediately.
    - 'as_completed' to collect results as they finish (fastest-first).
    - Place each result back into a pre-sized list by original index to
      preserve order (this keeps tests and debugging straightforward).
    """
    results: List[Tuple[str, int, str, float]] = [("", 0, "", 0.0)] * len(urls)
    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        future_to_index={}
        for i,url in enumerate(urls):
            fut=ex.submit(fetch_url, url, timeout_s)
            future_to_index[fut]=i

        for fut in as_completed(future_to_index):
            idx = future_to_index[fut]
            results[idx] = fut.result()
    return results