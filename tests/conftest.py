import pytest

@pytest.fixture()
def urls():
    u=[
    "https://jsonplaceholder.typicode.com/posts/1",
    "https://jsonplaceholder.typicode.com/posts/2",
    "https://jsonplaceholder.typicode.com/comments/1"]
    return u

@pytest.fixture
def http_sla_ms():
    return 2000  # per-request max latency budget in ms is 2000

@pytest.fixture
def request_timeout_s():
    return 5.0   # request timeout in seconds