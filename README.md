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

### 🔹 1. Helper Utilities
Small, reusable functions that improve code modularity and test coverage:
- **`word_count`** – counts the number of words in a string (text parsing + unit testing).
- **`merge_right_wins`** – merges two dictionaries where right-side values override left-side values (useful for configs).
- **`regex_search`** – validates response content with regex, allowing flexible pattern matching.

> **Why important?**  
> Demonstrates clean, unit-tested helper functions that are commonly reused in automation frameworks.

---

### 🔹 2. HTTP Checks
Health and performance validation of web endpoints:
- **`fetch_url` (sync)** – makes a single request using `requests`; validates status code, SLA latency, schema, and regex.
- **`fetch_many_threaded` (threaded)** – concurrent requests via `ThreadPoolExecutor`; demonstrates multithreading for faster checks.
- **`fetch_many_async` (async)** – non-blocking parallel requests using `httpx` + `asyncio`; shows async I/O patterns.

> **Why important?**  
> Highlights understanding of different concurrency models (synchronous vs threads vs async), a key concept in network automation.

---

### 🔹 3. SSH Checks
Automation of remote host diagnostics using `paramiko`:
- **`ssh_run`** – runs a command (e.g., `hostname`, `uptime`) on a remote host; captures `stdout`, `stderr`, and exit code.
- **`ssh_run_many_hosts`** – runs the same command across multiple hosts in parallel using threads; captures results and errors per host.

> **Why important?**  
> Demonstrates ability to automate checks on remote devices/servers — critical for Cisco network automation.

---

### 🔹 4. Pytest Integration
The framework is tightly coupled with pytest features:
- **Parametrized tests** – same logic runs across multiple URLs/hosts.
- **Fixtures** – reusable setup/teardown for shared configs.
- **Graceful skipping** – SSH tests are skipped if env vars (`SSH_HOST`, `SSH_USER`, `SSH_PASS`) are missing.
- **Helpful assertion messages** – ensures test failures give meaningful debugging info.

> **Why important?**  
> Shows knowledge of pytest best practices beyond just simple test cases.

---

### 🔹 5. Diagnostics & Robustness
Production-style checks for real-world reliability:
- **Latency/SLA checks** – verifies response times against thresholds (e.g., `HTTP_SLA_MS=1500` ms).
- **Regex validation** – ensures responses contain expected text/patterns.
- **Graceful error handling** – timeouts, connection errors, and invalid responses are logged without breaking the test suite.

> **Why important?**  
> Adds practical, production-like validation to the mini-project, making it more than a toy demo.
