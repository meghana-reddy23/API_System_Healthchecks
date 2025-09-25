import json
import time
import pytest
from jsonschema import validate

from http_sync import fetch_url,fetch_many_threaded
from helpers import regex_search

@pytest.mark.parametrize("check",["url","status","latency","nonempty","json_schema"])
def test_fetch_url_single_param_checks(urls,request_timeout_s,http_sla_ms,check):
    """
    Parametrized verification of the most important HTTP checks:
      - status: 200 OK
      - latency: within SLA budget
      - nonempty: body has content
      - json: body parses as valid JSON
      - schema: minimal field presence/type (id is int if present)
    """
    url=urls[1]
    (u,status,text,elapsed) = fetch_url(url,request_timeout_s)
    match check:
        case "url":
            assert u==url

        case "status":
            assert status == 200

        case "latency":
            assert elapsed*1000 < http_sla_ms

        case "nonempty":
            assert isinstance(text, str) and len(text) > 10

        case "json_schema":
            payload = json.loads(text)
            schema = {
                "type": "object",
                "properties": {
                    "id": {"type": "integer"},
                    "userId": {"type": "integer"},
                    "title": {"type": "string"},
                    "body": {"type": "string"},
                },
                "required": ["id"],
                "additionalProperties": True
            }
            validate(instance=payload, schema=schema)


@pytest.mark.parametrize("check",["status_code","order","regex","nonempty","speed","sla"])
def test_fetch_many_threaded_checks(urls, request_timeout_s,http_sla_ms,check):
    """Parametrized verification for fetch_many_threaded():
          - status_code: all 200
          - order: returned URLs preserve input order
          - regex: each body contains an "id": <number>
          - nonempty: bodies have content
          - speed: threaded wall time <= sequential (with small jitter margin)
    """
    t0=time.perf_counter()
    [fetch_url(u,request_timeout_s) for u in urls]
    sequential_time=time.perf_counter()-t0

    t1=time.perf_counter()
    threaded_results=fetch_many_threaded(urls,3,request_timeout_s)
    threaded_time=time.perf_counter()-t1

    match check:
        case "status_code":
            assert all(status == 200 for (_, status, _, _) in threaded_results)

        case "order":
            returned_urls =[u for (u,_,_,_) in threaded_results]
            assert returned_urls == urls

        case "regex":
            pattern=r'"id"\s*:\s*(\d+)'
            assert all(regex_search(pattern,text) for (_,_,text,_) in threaded_results)

        case "nonempty":
            assert all(isinstance(text, str) and len(text) > 10 for (_, _, text, _) in threaded_results)

        case "speed":
            assert threaded_time <= sequential_time

        case "sla":
            assert all((elapsed*1000<http_sla_ms) for (_,_,_,elapsed) in threaded_results)

