# Cisco Pytest Mini-Project

## 📌 About the Project
This project is a **pytest-based network automation mini-framework**, designed to showcase **Python + Pytest** skills for **Cisco SDET/Network Automation interviews**.  

The framework tests both **web endpoints** and **remote hosts** by combining:
- **HTTP health checks** (sync, threaded, async with `httpx`)
- **SSH health checks** (via `paramiko`)
- **Regex-based content validation**
- **Performance checks** (status, latency, SLA)
- **Concurrency approaches** (multithreading vs asyncio)
- **Pytest features** (parametrization, fixtures, skipping, logging)

The goal is to demonstrate the ability to write **modular, production-style test code** that can run across multiple environments with clear reporting.

---

## ⚙️ Features Implemented
- **Helper Utilities**  
  - `word_count`: simple text analysis  
  - `merge_right_wins`: dictionary merge with conflict resolution  
  - `regex_search`: regex-based content validator  

- **HTTP Checks**
  - `fetch_url`: single synchronous request (status, latency, schema validation)  
  - `fetch_many_threaded`: concurrent requests with `ThreadPoolExecutor`  
  - `fetch_many_async`: asynchronous requests with `httpx` + `asyncio`  

- **SSH Checks**
  - `ssh_run`: execute a single command on a remote host  
  - `ssh_run_many_hosts`: run the same command across multiple hosts in parallel  
  - Captures results/errors per host (never crashes entire suite)  

- **Pytest Integration**
  - Parametrized tests (multiple URLs/hosts)  
  - Fixtures for setup/teardown  
  - Skips if SSH credentials are not set via environment variables  
  - Helpful assertion messages for debugging  

- **Diagnostics**
  - SLA/latency checks (in ms)  
  - Regex validation for response content  
  - Graceful handling of timeouts and errors  

---

## 🏗️ Project Structure
