# ssh_client.py
import time
from typing import Any, Dict, List, Optional, Tuple
from concurrent.futures import ThreadPoolExecutor, as_completed

import paramiko


def ssh_run(host: str,user: str,password: str,command: str,*,port: int = 22,connect_timeout_s: float = 5.0,command_timeout_s: float = 5.0) -> Dict[str, Any]:
    """
    Open an SSH connection and run a single command.
    Returns a dict with stdout, stderr, exit_code, elapsed_ms, and error.
    Stores output in result dictionary.
    """
    start = time.perf_counter()

    result: Dict[str, Any] = {
        "host": host,
        "command": command,
        "stdout": "",
        "stderr": "",
        "exit_code": None,   # int on success
        "elapsed_ms": None,  # int milliseconds
        "error": None,       # str on failure
    }

    client: Optional[paramiko.SSHClient] = None

    try:
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

        # Connect
        client.connect(
            hostname=host,
            port=port,
            username=user,
            password=password,
            timeout=connect_timeout_s,     # socket connect timeout
            banner_timeout=connect_timeout_s, #wait for server’s welcome banner
            auth_timeout=connect_timeout_s, #wait for authentication to succeed
            allow_agent=False, #don’t use SSH agent
            look_for_keys=False, #don’t try SSH keys, just use password
        )

        # Run command (paramiko supports channel timeout)
        stdin, stdout, stderr = client.exec_command(command, timeout=command_timeout_s)

        out_str = stdout.read().decode(errors="replace")
        err_str = stderr.read().decode(errors="replace")
        exit_status = stdout.channel.recv_exit_status()

        result["stdout"] = out_str
        result["stderr"] = err_str
        result["exit_code"] = int(exit_status)

    except Exception as ex:
        result["error"] = str(ex)

    finally:
        if client is not None:
            try:
                client.close()
            except Exception:
                pass

        elapsed_ms = int((time.perf_counter() - start) * 1000)
        result["elapsed_ms"] = elapsed_ms
    return result


def ssh_run_many_hosts(
    hosts: List[str],
    user: str,
    password: str,
    command: str,
    *,
    port: int = 22,
    connect_timeout_s: float = 5.0,
    command_timeout_s: float = 5.0,
    max_workers: int = 5
) -> List[Dict[str, Any]]:
    """
    Run the SAME command on MANY hosts concurrently (thread pool).
    Returns a list of result dicts (same shape as ssh_run), in the SAME order as input 'hosts'.
    Never raises: errors are captured in each item's 'error' field.
    """
    results: List[Optional[Dict[str, Any]]] = [None] * len(hosts)

    def _task(idx: int, host: str) -> Tuple[int, Dict[str, Any]]:
        res = ssh_run(
            host=host,
            user=user,
            password=password,
            command=command,
            port=port,
            connect_timeout_s=connect_timeout_s,
            command_timeout_s=command_timeout_s,
        )
        return idx, res

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_task, i, h) for i, h in enumerate(hosts)]
        for fut in as_completed(futs):
            try:
                idx, res = fut.result()
                results[idx] = res
            except Exception as ex:
                # Extremely defensive; should be rare.
                idx = 0
                results[idx] = {
                    "host": hosts[idx] if hosts else "",
                    "command": command,
                    "stdout": "",
                    "stderr": "",
                    "exit_code": None,
                    "elapsed_ms": None,
                    "error": f"batch wrapper error: {ex}",
                }

    return [
        r if r is not None else {
            "host": "",
            "command": command,
            "stdout": "",
            "stderr": "",
            "exit_code": None,
            "elapsed_ms": None,
            "error": "internal: missing result"
        }
        for r in results
    ]


def ssh_run_batch(
    tasks: List[Dict[str, str]],
    *,
    port: int = 22,
    connect_timeout_s: float = 5.0,
    command_timeout_s: float = 5.0,
    max_workers: int = 5,
) -> List[Dict[str, Any]]:
    """
    Run DIFFERENT commands and/or credentials per task.
    Each task dict must have: host, user, password, command.
    Returns results in the SAME order as the input 'tasks'.
    """
    results: List[Optional[Dict[str, Any]]] = [None] * len(tasks)

    def _task(idx: int, t: Dict[str, str]) -> Tuple[int, Dict[str, Any]]:
        res = ssh_run(
            host=t["host"],
            user=t["user"],
            password=t["password"],
            command=t["command"],
            port=port,
            connect_timeout_s=connect_timeout_s,
            command_timeout_s=command_timeout_s,
        )
        return idx, res

    with ThreadPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_task, i, t) for i, t in enumerate(tasks)]
        for fut in as_completed(futs):
            try:
                idx, res = fut.result()
                results[idx] = res
            except Exception as ex:
                idx = 0
                results[idx] = {
                    "host": tasks[idx]["host"] if tasks else "",
                    "command": tasks[idx]["command"] if tasks else "",
                    "stdout": "",
                    "stderr": "",
                    "exit_code": None,
                    "elapsed_ms": None,
                    "error": f"batch wrapper error: {ex}",
                }

    return [
        r if r is not None else {
            "host": "",
            "command": "",
            "stdout": "",
            "stderr": "",
            "exit_code": None,
            "elapsed_ms": None,
            "error": "internal: missing result"
        }
        for r in results
    ]
