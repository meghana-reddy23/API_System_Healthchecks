# tests/test_ssh_client.py
import os
import pytest

from ssh_client import ssh_run, ssh_run_many_hosts, ssh_run_batch


def _have_creds() -> bool:
    return (
        os.getenv("SSH_HOST") is not None and
        os.getenv("SSH_USER") is not None and
        os.getenv("SSH_PASS") is not None
    )


@pytest.mark.skipif(not _have_creds(), reason="SSH env vars not set")
def test_ssh_run_single_hostname():
    host = os.getenv("SSH_HOST")
    user = os.getenv("SSH_USER")
    pw = os.getenv("SSH_PASS")

    res = ssh_run(
        host=host,
        user=user,
        password=pw,
        command="hostname",
        connect_timeout_s=5.0,
        command_timeout_s=5.0,
    )

    assert res["error"] is None
    assert res["exit_code"] == 0
    assert isinstance(res["elapsed_ms"], int)
    assert res["stdout"].strip() != ""


@pytest.mark.skipif(not _have_creds(), reason="SSH env vars not set")
def test_ssh_run_many_hosts_order_and_shape():
    host = os.getenv("SSH_HOST")
    user = os.getenv("SSH_USER")
    pw = os.getenv("SSH_PASS")

    # Using same host three times to simulate multiple hosts
    hosts = [host, host, host]
    res = ssh_run_many_hosts(
        hosts=hosts,
        user=user,
        password=pw,
        command="echo -n hello && hostname",
        max_workers=3,
        connect_timeout_s=5.0,
        command_timeout_s=5.0,
    )

    assert len(res) == len(hosts)
    for i, r in enumerate(res):
        assert r["host"] == hosts[i]
        assert r["error"] is None
        assert r["exit_code"] == 0
        assert isinstance(r["elapsed_ms"], int)
        assert "hello" in r["stdout"]


@pytest.mark.skipif(not _have_creds(), reason="SSH env vars not set")
def test_ssh_run_batch_different_commands():
    host = os.getenv("SSH_HOST")
    user = os.getenv("SSH_USER")
    pw = os.getenv("SSH_PASS")

    tasks = [
        {"host": host, "user": user, "password": pw, "command": "echo one"},
        {"host": host, "user": user, "password": pw, "command": "echo two"},
        {"host": host, "user": user, "password": pw, "command": "echo three"},
    ]
    res = ssh_run_batch(
        tasks,
        max_workers=3,
        connect_timeout_s=5.0,
        command_timeout_s=5.0,
    )

    assert len(res) == len(tasks)
    assert res[0]["error"] is None and "one" in res[0]["stdout"]
    assert res[1]["error"] is None and "two" in res[1]["stdout"]
    assert res[2]["error"] is None and "three" in res[2]["stdout"]
