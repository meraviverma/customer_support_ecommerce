# Learning log

A detailed record of how this project was built: every step's goal, the commands,
the full code with explanations, the concepts behind it, the mistakes made, and
interview questions with model answers.

**How to revise with this log**

1. Read a step's **Goal** and try to explain *why* it exists before reading on.
2. Re-type the code from memory, then compare.
3. Answer the **Interview questions** out loud before opening the answers
   (click "Model answer" to expand).
4. Re-read **Mistakes and fixes**: they are the things most likely to trip you up again.

---

## Contents

- [Step 1: Tools and repository](#step-1-tools-and-repository)
- [Step 2: First endpoint and first test](#step-2-first-endpoint-and-first-test)
- [Step 3: Configuration from environment variables](#step-3-configuration-from-environment-variables)
- [Step 4: Structured logging with request ids](#step-4-structured-logging-with-request-ids)
- [Step 5: Error handling](#step-5-error-handling)
- [Step 6: Chat endpoint with an LLM interface](#step-6-chat-endpoint-with-an-llm-interface)
- [Step 7: Docker and GitHub Actions CI](#step-7-docker-and-github-actions-ci)
- [All mistakes and fixes](#all-mistakes-and-fixes)
- [Command cheat sheet](#command-cheat-sheet)
- [Interview talking points](#interview-talking-points)

---

## Step 1: Tools and repository

### Goal

Set up a project the way a professional team does: a reproducible Python
environment, a clean folder layout and version control from the first minute.

### 1.1 Install uv

uv is a Python package and project manager. It replaces `pip`, `venv` and
`pip-tools` with one fast tool and writes a **lock file**.

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Mac or Linux:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Check it (reopen the terminal first):

```powershell
uv --version
```

Expected: `uv 0.11.x` (any recent version).

### 1.2 Create the project

Inside the project folder:

```powershell
uv init --package --python 3.12
```

| Part | Meaning |
| --- | --- |
| `uv init` | Create a new Python project. |
| `--package` | Use the **src layout** (code in `src/<package_name>/`). |
| `--python 3.12` | Pin Python 3.12; uv downloads it if missing and writes `.python-version`. |

Result:

```
customer_support_ecommerce/
├── .python-version        # pins Python 3.12 for this project
├── README.md
├── pyproject.toml         # project metadata and dependencies
└── src/
    └── customer_support_ecommerce/
        └── __init__.py
```

The package name comes from the folder name. The **import name** uses
underscores (`customer_support_ecommerce`); the **project name** in
`pyproject.toml` uses hyphens (`customer-support-ecommerce`). Python imports
cannot contain hyphens.

**Why the src layout?** Code lives in `src/`, so tests must import the
*installed* package rather than files that happen to sit next to them. This
catches packaging mistakes (missing files, wrong imports) early.

### 1.3 Add dependencies

```powershell
uv add fastapi "uvicorn[standard]"
uv add --dev pytest httpx2 ruff
```

| Package | Group | Purpose |
| --- | --- | --- |
| `fastapi` | app | The web framework. |
| `uvicorn[standard]` | app | The server that runs the app. `[standard]` adds faster extras. |
| `pytest` | dev | Test runner. |
| `httpx2` | dev | HTTP library used by FastAPI's `TestClient`. |
| `ruff` | dev | Linter and formatter. |

What `uv add` does automatically:

1. Adds the package to `pyproject.toml` (`dependencies` or `[dependency-groups] dev`).
2. Creates or updates **`uv.lock`** with the exact version of every package.
3. Creates **`.venv/`** (the project's private Python environment) and installs everything into it.

Rules:

- **Always use `uv add`**, never `pip install`. pip installs a package but does not
  record it in `pyproject.toml`, so CI, Docker and teammates won't get it.
- **Don't edit dependency lists by hand.** If you do, run `uv sync` afterwards.
- **App vs dev:** if the running app needs it, `uv add`; if only developers need
  it (tests, linting), `uv add --dev`. Production images stay smaller and safer.
- **Commit `uv.lock`, never commit `.venv`.**

`pyproject.toml` after adding (versions will differ):

```toml
[project]
name = "customer-support-ecommerce"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi>=0.12x",
    "uvicorn[standard]>=0.3x",
]

[dependency-groups]
dev = [
    "httpx2>=2.18",
    "pytest>=9.2",
    "ruff>=0.x",
]
```

### 1.4 Clean the starter code

Replace `src/customer_support_ecommerce/__init__.py` with:

```python
"""Support Copilot: AI customer support for e-commerce."""
```

Remove these lines from `pyproject.toml` (we run the app with uvicorn, not a script):

```toml
[project.scripts]
customer-support-ecommerce = "customer_support_ecommerce:main"
```

### 1.5 `.gitignore`

uv creates a `.gitignore` only when it creates the Git repository itself. If the
folder is already a Git repo (for example cloned from GitHub), create it by hand:

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
build/

# Virtual environment
.venv/

# Tool caches
.pytest_cache/
.ruff_cache/
.mypy_cache/

# Secrets: never commit
.env

# Editor and OS files
.vscode/
.DS_Store
Thumbs.db
```

Check with `git status`: `.venv` must not be listed.

### 1.6 Commit and push

```powershell
git add .
git commit -m "chore: initialise project with uv"
git push
```

**Conventional Commits:** prefix messages with the type of change.

| Prefix | Use for |
| --- | --- |
| `feat:` | A new feature |
| `fix:` | A bug fix |
| `test:` | Adding or changing tests |
| `docs:` | Documentation only |
| `chore:` | Setup, tooling, dependencies |
| `refactor:` | Code change that doesn't change behaviour |

### Interview questions: Step 1

**Q1. Why use a lock file?**

<details><summary>Model answer</summary>

It records the exact version of every package, including indirect dependencies,
so a laptop, CI and the Docker image install exactly the same thing. Builds are
reproducible and "works on my machine" bugs disappear.
</details>

**Q2. What is the src layout and why use it?**

<details><summary>Model answer</summary>

Application code lives in `src/<package>/` instead of the project root. Tests
then import the installed package, not loose files, so packaging mistakes are
caught early.
</details>

**Q3. Why separate app and dev dependencies?**

<details><summary>Model answer</summary>

Production only installs what the app needs to run. Test and lint tools stay out
of the production image, which keeps it smaller, faster to build and with fewer
packages that could have vulnerabilities.
</details>

---

## Step 2: First endpoint and first test

### Goal

Get a running web service with one endpoint and one automated test, and learn
the patterns every later step builds on.

### 2.1 The app: `src/customer_support_ecommerce/main.py`

```python
"""Application entry point."""

from fastapi import FastAPI


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    app = FastAPI(title="Support Copilot API", version="0.1.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
```

| Line | What it does |
| --- | --- |
| `def create_app()` | An **application factory**: a function that builds the app. Each test can build a fresh app, so tests never share hidden state. |
| `FastAPI(title=..., version=...)` | Creates the app; title and version appear in the generated docs. |
| `@app.get("/health")` | Registers a function to handle `GET /health`. |
| `async def` | Async handler: while waiting on I/O (later: LLM calls, databases), the server can handle other requests. |
| `-> dict[str, str]` | Type hint: FastAPI uses it to document the response; type checkers use it to find bugs. |
| `app = create_app()` | A module-level app for uvicorn to run. |

**What is `/health`?** A **liveness** endpoint. Docker, Kubernetes and load
balancers call it regularly; if it stops answering, they restart the container.

### 2.2 Run it

```powershell
uv run uvicorn customer_support_ecommerce.main:app --reload
```

- `customer_support_ecommerce.main:app` = "in module `customer_support_ecommerce/main.py`, use the variable `app`".
- `--reload` restarts the server when a file changes. Development only.

Expected terminal output:

```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete.
```

- http://127.0.0.1:8000/health returns `{"status":"ok"}`
- http://127.0.0.1:8000/docs shows interactive documentation generated by FastAPI.

### 2.3 The test: `tests/test_health.py`

The `tests/` folder sits in the project root, next to `src/`.

```python
from fastapi.testclient import TestClient

from customer_support_ecommerce.main import create_app


def test_health_returns_ok() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- **`TestClient`** calls the app in memory: no server, no network, fast.
- **Arrange → Act → Assert:** build the client, make one call, check the result.
  Blank lines separate the three parts for readability.
- Test function names start with `test_` so pytest finds them, and describe the
  expected behaviour.

Run:

```powershell
uv run pytest -q
```

Expected:

```
.                                                              [100%]
1 passed in 0.35s
```

### 2.4 Import order (PEP 8)

Group imports in three blocks separated by a blank line:

```python
import json                      # 1. standard library
import logging

import pytest                    # 2. third-party packages
from fastapi import FastAPI

from customer_support_ecommerce.main import create_app   # 3. your own package
```

`uv run ruff check --fix .` sorts and groups imports automatically.

### 2.5 Lint and format

```powershell
uv run ruff check .      # find problems (unused imports, bugs, style)
uv run ruff format .     # reformat code consistently
```

### 2.6 Why `uv run` matters

`uv run <command>` always runs inside the project's `.venv`, synced with
`pyproject.toml` and `uv.lock`. Typing `pytest` or `python` alone uses whatever
Windows finds first in PATH, which may be a different Python with different
packages (**environment drift**).

Check which Python runs:

```powershell
uv run python -c "import sys; print(sys.executable)"
```

Expected: a path ending in `.venv\Scripts\python.exe`.

In VS Code: **Ctrl+Shift+P → Python: Select Interpreter → `.\.venv\Scripts\python.exe`**.
The bottom-right corner should show `customer-support-ecommerce (3.12)`.

### Interview questions: Step 2

**Q1. Why does the test call `create_app()` instead of importing `app`?**

<details><summary>Model answer</summary>

Each test gets a fresh app, so state or settings changed in one test can't leak
into another. It also lets tests build the app with different settings.
</details>

**Q2. What is a health endpoint for?**

<details><summary>Model answer</summary>

Orchestrators (Docker, Kubernetes) and load balancers call it to check the
process is alive, and restart the container if it stops responding.
</details>

**Q3. Why use `async def` for endpoints?**

<details><summary>Model answer</summary>

While one request waits on I/O (an LLM API, a database), the server can work on
other requests. LLM apps are mostly waiting on network calls, so this matters a lot.
</details>

---

## Step 3: Configuration from environment variables

### Goal

Keep configuration and secrets (soon: API keys) out of the code. The same code
must run locally, in CI and in production with different settings.

### 3.1 Install

```powershell
uv add pydantic-settings
```

### 3.2 `src/customer_support_ecommerce/core/config.py`

Create the folder `core/` **inside** `src/customer_support_ecommerce/`, with an
empty `__init__.py`.

```python
"""Application settings loaded from environment variables."""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed, validated configuration. Invalid values fail at startup."""

    model_config = SettingsConfigDict(env_file=".env", env_prefix="APP_", extra="ignore")

    app_name: str = "customer-support-copilot"
    env: Literal["local", "dev", "staging", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
    log_json: bool = True  # added in Step 4
    llm_provider: Literal["fake", "anthropic", "huggingface"] = "fake"


@lru_cache
def get_settings() -> Settings:
    """Read the environment once and reuse the same Settings object."""
    return Settings()
```

| Part | What it does |
| --- | --- |
| `BaseSettings` | Fills each field from an environment variable. |
| `env_prefix="APP_"` | `env` is read from `APP_ENV`, `log_level` from `APP_LOG_LEVEL`. The prefix avoids clashes with other programs' variables. |
| `env_file=".env"` | Also reads a local `.env` file (convenient on a laptop). |
| `extra="ignore"` | Unknown variables in `.env` don't cause errors. |
| `Literal[...]` | Only the listed values are allowed (see 3.3). |
| Default values | Safe defaults (`local`, `fake` LLM): the app and tests run with no setup. |
| `@lru_cache` | The function runs once; later calls return the same object. The environment is read once. |

**12-factor app principle:** configuration lives in the environment, not in code.

### 3.3 What `Literal` does (and why it matters)

`Literal` turns a free-text box into a dropdown menu: only the listed values are
accepted. It is **validation**, not a speed optimisation.

Demo (`literal_demo.py`, throwaway, don't commit):

```python
from typing import Literal

from pydantic import BaseModel, ValidationError


class ConfigWithStr(BaseModel):
    env: str


class ConfigWithLiteral(BaseModel):
    env: Literal["local", "dev", "staging", "prod"]


print("--- With str ---")
config = ConfigWithStr(env="production")  # typo: should be "prod"
print("Loaded:", config.env)
if config.env == "prod":
    print("Using production database")
else:
    print("Using TEST database  <-- silent bug!")

print()
print("--- With Literal ---")
print("Valid value:", ConfigWithLiteral(env="prod").env)
try:
    ConfigWithLiteral(env="production")
except ValidationError as error:
    print("Rejected!")
    print(error)
```

Run: `uv run python literal_demo.py`

Output:

```
--- With str ---
Loaded: production
Using TEST database  <-- silent bug!

--- With Literal ---
Valid value: prod
Rejected!
1 validation error for ConfigWithLiteral
env
  Input should be 'local', 'dev', 'staging' or 'prod' [type=literal_error, input_value='production', input_type=str]
```

- With `str`, the typo is accepted, the `if` check is silently false and the app
  misbehaves with no error: a **silent bug**.
- With `Literal`, the typo is rejected immediately. Because `Settings` is built at
  startup, the server **refuses to start** until the typo is fixed: **fail fast**.
- Bonus: the allowed values are documented in code, and editors autocomplete them.
- SQL equivalent: `CHECK (env IN ('local', 'dev', 'staging', 'prod'))`.

### 3.4 Use the settings and add `/ready`

`main.py` at the end of Step 3:

```python
"""Application entry point."""

from fastapi import FastAPI

from customer_support_ecommerce.core.config import get_settings


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title=settings.app_name, version="0.1.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    async def ready() -> dict[str, str]:
        return {"status": "ready", "env": settings.env, "llm_provider": settings.llm_provider}

    return app


app = create_app()
```

**Liveness vs readiness:**

| Endpoint | Question | If it fails |
| --- | --- | --- |
| `/health` (liveness) | Is the process alive? | Restart the container. |
| `/ready` (readiness) | Can it serve traffic? (later: DB and LLM reachable) | Stop sending traffic to it, but don't restart. |

### 3.5 `.env` and `.env.example`

`.env.example` (committed, documents which settings exist):

```
APP_ENV=local
APP_LOG_LEVEL=INFO
APP_LOG_JSON=true
APP_LLM_PROVIDER=fake
```

Create your local copy (never committed; `.gitignore` excludes it):

```powershell
Copy-Item .env.example .env
```

**Why:** `.env` will hold secrets such as API keys. A key pushed to a public repo
is found by scanning bots within minutes. `.env.example` holds only names and
safe values so others know what to configure.

### 3.6 Tests

`tests/test_config.py`:

```python
import pytest
from pydantic import ValidationError

from customer_support_ecommerce.core.config import Settings


def test_defaults_are_safe(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("APP_ENV", raising=False)

    settings = Settings(_env_file=None)

    assert settings.env == "local"
    assert settings.llm_provider == "fake"


def test_environment_variable_overrides_default(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "prod")

    settings = Settings(_env_file=None)

    assert settings.env == "prod"


def test_invalid_value_fails_fast(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("APP_ENV", "production")

    with pytest.raises(ValidationError):
        Settings(_env_file=None)
```

Added to `tests/test_health.py`:

```python
def test_ready_reports_environment() -> None:
    client = TestClient(create_app())

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
```

| Tool | What it does |
| --- | --- |
| `monkeypatch.setenv / delenv` | Sets or removes an environment variable for one test only, then restores it. |
| `Settings(_env_file=None)` | Ignores the developer's personal `.env`, so the result depends only on what the test sets: same on every machine and in CI. |
| `pytest.raises(ValidationError)` | Asserts that an error **does** happen. |
| `/ready` test checks only `status` | `env` and `llm_provider` depend on the local `.env`; a test must not depend on machine-specific values. |

Run with names listed:

```powershell
uv run pytest -v
```

Expected: **5 passed**. Always check the **count**, not only "no failures":
a test you forgot to write passes silently.

### 3.7 Experiment

1. Run the server; open `/ready` → `{"status":"ready","env":"local","llm_provider":"fake"}`.
2. Set `APP_ENV=dev` in `.env`, restart → `"env":"dev"`. Behaviour changed without changing code.
3. Set `APP_ENV=production`, restart → the server refuses to start:
   `Input should be 'local', 'dev', 'staging' or 'prod'`. Fail fast. Set it back.

### Interview questions: Step 3

**Q1. Why `Literal["local", "dev", "staging", "prod"]` instead of `str`?**

<details><summary>Model answer</summary>

It restricts the value to known options, so a config typo fails at startup
instead of silently misbehaving in production. It also documents the allowed
values and enables autocomplete.
</details>

**Q2. Why do the tests use `Settings(_env_file=None)`?**

<details><summary>Model answer</summary>

So the test doesn't read the developer's local `.env`. The result then depends
only on what the test sets, and is the same on every machine and in CI.
</details>

**Q3. Which file goes to GitHub, `.env` or `.env.example`, and why?**

<details><summary>Model answer</summary>

`.env.example`, because it documents which settings exist using safe values.
`.env` never does, because it contains secrets like API keys. (`.gitignore` is
*how* we keep it out; secrets are *why*.)
</details>

**Q4. How do you manage secrets in production?**

<details><summary>Model answer</summary>

Never in code or Git. They are injected as environment variables at runtime,
usually from a secret manager (Azure Key Vault, AWS Secrets Manager, Kubernetes
secrets), and the app reads them through a typed settings class.
</details>

---

## Step 4: Structured logging with request ids

### Goal

Make every request traceable. When thousands of requests run at once, you must
be able to find every log line for one specific request, and filter logs by
fields such as status or latency.

### How it works

```
Request ─▶ Middleware: assign id "3f9c1a7e", start timer
              │
              ├─▶ your code logs ─▶ {"msg": "...", "request_id": "3f9c1a7e"}
              │
              ◀─ response + header X-Request-ID: 3f9c1a7e
           Middleware logs: {"msg": "request", "path": "/health", "status": 200,
                             "latency_ms": 1.4, "request_id": "3f9c1a7e"}
```

### 4.1 Setting

In `core/config.py`, under `log_level`:

```python
    log_json: bool = True
```

Add `APP_LOG_JSON=true` to `.env.example` and `.env`. JSON is for machines
(production); plain text is easier to read locally.

### 4.2 `src/customer_support_ecommerce/core/logging.py`

```python
"""Structured JSON logging with a request id on every line."""

import json
import logging
import sys
from contextvars import ContextVar
from datetime import UTC, datetime
from typing import Any

# The id of the request currently being handled. Each concurrent request
# (each async task) sees its own value.
request_id_ctx: ContextVar[str] = ContextVar("request_id", default="-")


class RequestIdFilter(logging.Filter):
    """Copy the current request id onto every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_ctx.get()
        return True


class JsonFormatter(logging.Formatter):
    """Render each log record as one JSON object per line."""

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "ts": datetime.now(UTC).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "msg": record.getMessage(),
            "request_id": getattr(record, "request_id", "-"),
        }
        fields = getattr(record, "fields", None)
        if isinstance(fields, dict):
            payload.update(fields)
        if record.exc_info:
            payload["exc_info"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def configure_logging(level: str, json_logs: bool) -> None:
    """Set up the root logger once, when the app starts."""
    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(RequestIdFilter())
    if json_logs:
        handler.setFormatter(JsonFormatter())
    else:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s %(name)s [%(request_id)s] %(message)s"
            )
        )

    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
```

**Python logging in three parts:** a **logger** creates records → a **filter**
can modify them → a **formatter** turns them into text. A **handler** decides
where the text goes (here: stdout, which Docker and cloud platforms collect).

| Piece | What it does |
| --- | --- |
| `ContextVar` | A "per-request global". Many requests run at once on one thread as async tasks; a normal global would be overwritten by another request. A ContextVar keeps a separate value per request. |
| `RequestIdFilter` | Before each line is written, copies the current request id onto the record, so code never passes the id around by hand. |
| `JsonFormatter` | Builds a JSON object: UTC timestamp, level, logger name, message, request id, plus any extra `fields`. `default=str` turns non-JSON values (dates, ids) into strings instead of crashing. |
| `exc_info` | When an exception is logged, the stack trace is included in the JSON. |
| `configure_logging()` | Called once at startup. `handlers.clear()` prevents duplicate lines when called again (e.g. in tests). |

Example output, JSON on:

```json
{"ts": "2026-12-29T14:22:17.243898+00:00", "level": "INFO", "logger": "customer_support_ecommerce.access", "msg": "request", "request_id": "edadf2279b2a486f9abbe5bc22dfcbc8", "method": "GET", "path": "/health", "status": 200, "latency_ms": 1.8}
```

JSON off (note: extra fields are not shown, another reason production uses JSON):

```
2026-12-29 19:34:13,741 INFO customer_support_ecommerce.access [3f9c1a7e] request
```

### 4.3 `src/customer_support_ecommerce/api/middleware.py`

Create the folder `api/` inside `src/customer_support_ecommerce/`, with an empty `__init__.py`.

**Middleware** is code that runs around every request: before the endpoint runs
and after it returns. It's the place for things every request needs: ids,
timing, access logs.

```python
"""Middleware that gives every request an id and logs it."""

import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from customer_support_ecommerce.core.logging import request_id_ctx

logger = logging.getLogger("customer_support_ecommerce.access")

REQUEST_ID_HEADER = "X-Request-ID"
MAX_REQUEST_ID_LENGTH = 64


def _clean_request_id(value: str | None) -> str:
    """Reuse a caller's id if it is safe; otherwise create a new one."""
    if value and len(value) <= MAX_REQUEST_ID_LENGTH and value.replace("-", "").isalnum():
        return value
    return uuid.uuid4().hex


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign a request id, time the request and write one access log line."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = _clean_request_id(request.headers.get(REQUEST_ID_HEADER))
        token = request_id_ctx.set(request_id)
        start = time.perf_counter()
        try:
            response = await call_next(request)
            latency_ms = round((time.perf_counter() - start) * 1000, 1)
            response.headers[REQUEST_ID_HEADER] = request_id
            logger.info(
                "request",
                extra={
                    "fields": {
                        "method": request.method,
                        "path": request.url.path,
                        "status": response.status_code,
                        "latency_ms": latency_ms,
                    }
                },
            )
            return response
        finally:
            request_id_ctx.reset(token)
```

| Part | What it does and why |
| --- | --- |
| Reuse incoming `X-Request-ID` | If an API gateway already assigned an id, reuse it so one id follows the request across services (**distributed tracing**). |
| `_clean_request_id` | The header is **untrusted input**. Accept only short ids with letters, numbers and hyphens; otherwise generate one. Prevents **log injection** (newlines creating fake log lines) and huge values filling disks. |
| `uuid.uuid4().hex` | Random 32-character id; effectively never repeats. |
| `time.perf_counter()` | High-precision clock for measuring durations. `time.time()` follows the system clock, which can jump. |
| `await call_next(request)` | Runs the actual endpoint. |
| `extra={"fields": {...}}` | Attaches structured data; `JsonFormatter` merges it into the JSON. |
| `try / finally` + `reset(token)` | The id is always cleared afterwards, so it can never leak into another request. |
| `_` prefix on `_clean_request_id` | Convention: internal helper, not part of the module's public interface. |
| Constants in CAPITALS | `REQUEST_ID_HEADER`, `MAX_REQUEST_ID_LENGTH`: no "magic values" buried in code. |

### 4.4 `main.py` at the end of Step 4

```python
"""Application entry point."""

from fastapi import FastAPI

from customer_support_ecommerce.api.middleware import RequestContextMiddleware
from customer_support_ecommerce.core.config import get_settings
from customer_support_ecommerce.core.logging import configure_logging


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(RequestContextMiddleware)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    async def ready() -> dict[str, str]:
        return {
            "status": "ready",
            "env": settings.env,
            "llm_provider": settings.llm_provider,
        }

    return app


app = create_app()
```

### 4.5 Tests

`tests/test_request_id.py` (API tests, through HTTP):

```python
from fastapi.testclient import TestClient

from customer_support_ecommerce.main import create_app


def test_response_has_generated_request_id() -> None:
    client = TestClient(create_app())

    response = client.get("/health")

    assert len(response.headers["X-Request-ID"]) == 32


def test_valid_incoming_request_id_is_reused() -> None:
    client = TestClient(create_app())

    response = client.get("/health", headers={"X-Request-ID": "gateway-123"})

    assert response.headers["X-Request-ID"] == "gateway-123"


def test_unsafe_incoming_request_id_is_replaced() -> None:
    client = TestClient(create_app())

    response = client.get("/health", headers={"X-Request-ID": "bad id; DROP TABLE"})

    assert response.headers["X-Request-ID"] != "bad id; DROP TABLE"
    assert len(response.headers["X-Request-ID"]) == 32
```

`tests/test_logging.py` (a **unit test**: tests one class directly, no HTTP):

```python
import json
import logging

from customer_support_ecommerce.core.logging import (
    JsonFormatter,
    RequestIdFilter,
    request_id_ctx,
)


def test_json_log_line_contains_request_id_and_fields() -> None:
    record = logging.LogRecord(
        name="test",
        level=logging.INFO,
        pathname=__file__,
        lineno=1,
        msg="hello %s",
        args=("world",),
        exc_info=None,
    )
    record.fields = {"latency_ms": 12.5}
    token = request_id_ctx.set("abc123")
    try:
        RequestIdFilter().filter(record)
    finally:
        request_id_ctx.reset(token)

    payload = json.loads(JsonFormatter().format(record))

    assert payload["msg"] == "hello world"
    assert payload["level"] == "INFO"
    assert payload["request_id"] == "abc123"
    assert payload["latency_ms"] == 12.5
```

Expected: `uv run pytest -v` → **9 passed**.

### 4.6 See it live

```powershell
uv run uvicorn customer_support_ecommerce.main:app --reload --no-access-log
```

`--no-access-log` turns off uvicorn's own access line, because our middleware
writes a better one. Each request prints one JSON line with its own id and
latency. In the browser (F12 → Network → click the request → Response Headers),
`X-Request-ID` matches the id in the terminal.

### Interview questions: Step 4

**Q1. Why a `ContextVar` for the request id instead of a global variable?**

<details><summary>Model answer</summary>

Many requests run at once in the same thread. A normal global would be
overwritten by another request; a ContextVar keeps a separate value per request.
</details>

**Q2. Why not blindly reuse the caller's `X-Request-ID`?**

<details><summary>Model answer</summary>

The header is untrusted input. We validate length and characters to prevent log
injection and oversized values; only safe ids are reused. (We *do* reuse safe ids,
so one id follows the request across services.)
</details>

**Q3. Why JSON logs in production?**

<details><summary>Model answer</summary>

Each value is a named field, so logs are queryable: filter by `request_id`,
`status = 500`, or `latency_ms > 2000`, and build dashboards and alerts. Plain
text needs fragile regex parsing.
</details>

**Q4. How would you debug a customer complaint about one failed request?**

<details><summary>Model answer</summary>

Get the `X-Request-ID` from the response (or the time window), search the logs
for that id, and read every line for that request in order: path, status,
latency and any error with its stack trace.
</details>

**General rule:** anything from outside the service (headers, request bodies,
uploaded files, and later, text the LLM reads) is untrusted and must be validated.

---

## Step 5: Error handling

### Goal

Every error the API returns has **one shape**, carries the **request id**, and
**never leaks internals** (stack traces, secrets, paths) to the client.

Before this step, errors came in three different shapes:

| What went wrong | What the client got |
| --- | --- |
| Unknown URL | `{"detail": "Not Found"}` |
| Bad input | `{"detail": [{"type": "int_parsing", "loc": [...], ...}]}` |
| A bug in the code | `Internal Server Error` as plain text |

After this step, every error looks like:

```json
{"error": {"code": "not_found", "message": "Order A123 not found.", "request_id": "edadf227..."}}
```

- `code`: stable and machine-readable (the frontend can write `if code == "not_found"`).
- `message`: human-readable.
- `request_id`: support can find the logs immediately.

### How errors flow

```
Request
  │
  ▼
RequestContextMiddleware ── sets request id
  │   catches UNEXPECTED errors (bugs) ─▶ logs full stack trace
  │                                      ─▶ returns safe 500 JSON
  ▼
FastAPI exception handlers ── EXPECTED errors:
  │   AppError (e.g. NotFoundError)   ─▶ 404 / 503 ... JSON
  │   RequestValidationError          ─▶ 422 JSON
  │   HTTPException (unknown route)   ─▶ 404 JSON
  ▼
Your endpoint
```

| Kind | Examples | Handled by | Logged as |
| --- | --- | --- | --- |
| **Expected** | Order not found, bad input, LLM provider down | Exception handlers | `warning` (normal business) |
| **Unexpected** | A bug: attribute of `None`, division by zero | Middleware | `exception` (error + full stack trace) |

### 5.1 `src/customer_support_ecommerce/core/errors.py`

```python
"""One consistent error format for every failure the API returns.

Every error response looks like this, so clients handle errors in one place:

    {"error": {"code": "not_found", "message": "...", "request_id": "..."}}
"""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from customer_support_ecommerce.core.logging import request_id_ctx

logger = logging.getLogger(__name__)


class AppError(Exception):
    """Base class for errors we raise on purpose, with a stable code and status."""

    status_code: int = 500
    code: str = "internal_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    """A requested resource (order, customer, document) does not exist."""

    status_code = 404
    code = "not_found"


class LLMUnavailableError(AppError):
    """The language model provider failed, timed out or is not configured."""

    status_code = 503
    code = "llm_unavailable"


def error_body(code: str, message: str) -> dict[str, dict[str, str]]:
    """Build the standard error payload, including the current request id."""
    return {
        "error": {"code": code, "message": message, "request_id": request_id_ctx.get()}
    }


async def _handle_app_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, AppError):  # narrows the type for the type checker
        raise exc
    logger.warning(
        "app_error", extra={"fields": {"code": exc.code, "detail": exc.message}}
    )
    return JSONResponse(
        status_code=exc.status_code, content=error_body(exc.code, exc.message)
    )


async def _handle_validation_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, RequestValidationError):
        raise exc
    first = exc.errors()[0] if exc.errors() else {}
    location = ".".join(str(part) for part in first.get("loc", []))
    message = f"{location}: {first.get('msg', 'invalid request')}"
    return JSONResponse(
        status_code=422, content=error_body("validation_error", message)
    )


async def _handle_http_error(_: Request, exc: Exception) -> JSONResponse:
    if not isinstance(exc, StarletteHTTPException):
        raise exc
    code = "not_found" if exc.status_code == 404 else "http_error"
    return JSONResponse(
        status_code=exc.status_code,
        content=error_body(code, str(exc.detail)),
        headers=exc.headers,
    )


def register_error_handlers(app: FastAPI) -> None:
    """Register handlers for expected errors.

    Unexpected errors (bugs) are caught in RequestContextMiddleware instead.
    """
    app.add_exception_handler(AppError, _handle_app_error)
    app.add_exception_handler(RequestValidationError, _handle_validation_error)
    app.add_exception_handler(StarletteHTTPException, _handle_http_error)
```

| Part | What it does and why |
| --- | --- |
| `class AppError(Exception)` | Our own **exception hierarchy**: every error raised on purpose has a fixed `status_code` and `code`. |
| `NotFoundError(AppError)` | A **subclass** overriding two class attributes; a new error type takes 3 lines. |
| `LLMUnavailableError` | 503 = "service unavailable"; ready for when real LLMs are added. |
| `super().__init__(message)` | Calls the parent `Exception` constructor, so `str(error)` and tracebacks show the message. |
| `error_body()` | The single place that defines the error shape: change it once, every error changes. |
| Handlers take `exc: Exception` | FastAPI's typing requires that signature. `if not isinstance(...): raise exc` **narrows** the type so the type checker knows `exc.code` exists. Unlike `assert`, it can't be switched off with `python -O`. |
| `_handle_validation_error` | Turns Pydantic's long error list into one line, e.g. `query.limit: Input should be a valid integer...`. `loc` = location (`query`, `body`, `path`) + field name. |
| `StarletteHTTPException` | Covers unknown routes (404) and wrong methods (405). FastAPI's `HTTPException` is a subclass of it, so one handler covers both. |
| `headers=exc.headers` | Keeps headers some errors need (e.g. `Allow` on 405). |
| `logger.warning` | Expected errors are normal events: no stack trace, no alert. |

### 5.2 Middleware catches unexpected errors

Only the inner `try / except` is new compared with Step 4:

```python
"""Request middleware: ids, access logs and safe handling of unexpected errors."""

import logging
import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import JSONResponse, Response

from customer_support_ecommerce.core.errors import error_body
from customer_support_ecommerce.core.logging import request_id_ctx

logger = logging.getLogger("customer_support_ecommerce.access")

REQUEST_ID_HEADER = "X-Request-ID"
MAX_REQUEST_ID_LENGTH = 64


def _clean_request_id(value: str | None) -> str:
    """Reuse a caller's id if it is safe; otherwise create a new one."""
    if value and len(value) <= MAX_REQUEST_ID_LENGTH and value.replace("-", "").isalnum():
        return value
    return uuid.uuid4().hex


class RequestContextMiddleware(BaseHTTPMiddleware):
    """Assign a request id, log the request and turn bugs into safe 500s."""

    async def dispatch(
        self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        request_id = _clean_request_id(request.headers.get(REQUEST_ID_HEADER))
        token = request_id_ctx.set(request_id)
        start = time.perf_counter()
        try:
            try:
                response = await call_next(request)
            except Exception:
                # A bug escaped our code. Log the full stack trace (with the
                # request id), but never send internal details to the client.
                logger.exception("unhandled_error")
                response = JSONResponse(
                    status_code=500,
                    content=error_body(
                        "internal_error", "Something went wrong. Please try again."
                    ),
                )
            latency_ms = round((time.perf_counter() - start) * 1000, 1)
            response.headers[REQUEST_ID_HEADER] = request_id
            logger.info(
                "request",
                extra={
                    "fields": {
                        "method": request.method,
                        "path": request.url.path,
                        "status": response.status_code,
                        "latency_ms": latency_ms,
                    }
                },
            )
            return response
        finally:
            request_id_ctx.reset(token)
```

| Part | Why |
| --- | --- |
| Catch bugs here, not in an exception handler | The middleware still knows the request id. A FastAPI handler for `Exception` runs in Starlette's outermost layer, after the id has been cleared, and the 500 would lose its id. |
| `logger.exception(...)` | Logs at ERROR level **with** the stack trace; `JsonFormatter` puts it in `exc_info`. Developers see everything; clients see nothing internal. |
| `except Exception`, never bare `except:` | A bare `except:` also catches `KeyboardInterrupt` and `SystemExit`, so Ctrl+C would stop working. |
| Code after `except` runs for both cases | Even a 500 gets a request id header and an access log line. |

### 5.3 `main.py`: register the handlers

```python
from customer_support_ecommerce.core.errors import register_error_handlers
...
    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)
```

### 5.4 Tests: `tests/test_errors.py`

The real app has no failing endpoints yet, so the test adds **test-only routes**
that fail in different ways (a common trick for testing infrastructure code).

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

from customer_support_ecommerce.core.errors import NotFoundError
from customer_support_ecommerce.main import create_app


def _app_with_test_routes() -> FastAPI:
    """The real app plus three routes that fail in different ways."""
    app = create_app()

    @app.get("/test/orders/{order_id}")
    async def get_order(order_id: str) -> dict[str, str]:
        raise NotFoundError(f"Order {order_id} not found.")

    @app.get("/test/items")
    async def list_items(limit: int) -> dict[str, int]:
        return {"limit": limit}

    @app.get("/test/boom")
    async def boom() -> dict[str, str]:
        raise RuntimeError("database password is hunter2")

    return app


def test_app_error_uses_standard_format() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/test/orders/A123")

    assert response.status_code == 404
    error = response.json()["error"]
    assert error["code"] == "not_found"
    assert error["message"] == "Order A123 not found."
    assert error["request_id"] == response.headers["X-Request-ID"]


def test_invalid_input_returns_validation_error() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/test/items", params={"limit": "abc"})

    assert response.status_code == 422
    error = response.json()["error"]
    assert error["code"] == "validation_error"
    assert error["message"].startswith("query.limit")


def test_unknown_route_returns_not_found() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/does-not-exist")

    assert response.status_code == 404
    assert response.json()["error"]["code"] == "not_found"


def test_unexpected_error_returns_safe_500() -> None:
    client = TestClient(_app_with_test_routes())

    response = client.get("/test/boom")

    assert response.status_code == 500
    error = response.json()["error"]
    assert error["code"] == "internal_error"
    assert "hunter2" not in response.text
    assert error["request_id"] == response.headers["X-Request-ID"]
```

| Test | Proves |
| --- | --- |
| `test_app_error_uses_standard_format` | Our errors use the standard shape; body `request_id` matches the header. |
| `test_invalid_input_returns_validation_error` | Bad input becomes one readable 422 message. |
| `test_unknown_route_returns_not_found` | FastAPI's built-in 404 also uses our format. |
| `test_unexpected_error_returns_safe_500` | **Security test:** a secret in the exception message never reaches the client. |

`params={"limit": "abc"}` builds the query string `?limit=abc`.

Expected: `uv run pytest -v` → **13 passed**.

### 5.5 See it live

- http://127.0.0.1:8000/does-not-exist → `{"error":{"code":"not_found","message":"Not Found","request_id":"..."}}`
- A temporary `/boom` route raising `RuntimeError("secret detail")`: the browser gets the
  generic message; the terminal shows an `unhandled_error` JSON line whose `exc_info`
  has the full stack trace. Same request id in both. (Remove the route afterwards.)

### Interview questions: Step 5

**Q1. Why return a generic message for 500 errors instead of the real exception message?**

<details><summary>Model answer</summary>

Security. Exception messages and stack traces can leak secrets, file paths, SQL
and library versions, which give attackers a map of the system. The client gets
a generic message plus the request id; the full details go to the logs, which
only the team can read.
</details>

**Q2. Why log "order not found" as a warning but a bug with `logger.exception`?**

<details><summary>Model answer</summary>

Expected errors are normal events, so a warning without a stack trace is enough.
Bugs are logged as errors with the full trace because they need fixing, and
ERROR logs drive alerts. Logging normal events as errors would cause alert
fatigue, and real bugs would get missed.
</details>

**Q3. Why catch unexpected errors in the middleware rather than in an exception handler?**

<details><summary>Model answer</summary>

The middleware wraps everything, so no bug can escape it, and it still knows the
request id. A FastAPI handler for `Exception` runs in Starlette's outermost layer,
after the request id has been cleared, so the 500 response would lose its id.
</details>

**Q4. Why have a stable `code` field as well as a `message`?**

<details><summary>Model answer</summary>

Clients branch on the code (`if code == "not_found"`), which never changes.
The message is for humans and may be reworded or translated without breaking
any client.
</details>

**How to answer any "why" question:** imagine the system *without* the feature
and describe what goes wrong. That is the reason.

---

## Step 6: Chat endpoint with an LLM interface

### Goal

Build `POST /v1/chat`, the endpoint customers talk to, with a **fake LLM** behind
it, so the whole flow works and is tested with no API key and no cost. Adding a
real model later means **one new class and one setting change**.

### Architecture: layers

```
HTTP request  POST /v1/chat  {"session_id": "s1", "message": "Where is my order?"}
     │
     ▼
┌──────────────────────┐
│ ROUTE (api/routes)    │  HTTP only: validate input (schema), call the service
└──────────┬───────────┘
           │ ChatRequest
           ▼
┌──────────────────────┐
│ SERVICE (services)    │  Business logic: prompt, LLM call, latency,
│ ChatService           │  token logging, build the response
└──────────┬───────────┘
           │ generate(system, user)
           ▼
┌──────────────────────┐
│ LLMClient (interface) │  "anything with an async generate() method"
└──────────┬───────────┘
     ┌─────┴──────────────┬───────────────────┐
     ▼                    ▼                   ▼
  FakeLLM            AnthropicLLM        HuggingFaceLLM
  (now)              (Phase 1)           (Phase 1)
```

Each layer knows only the one below it. The route doesn't know about LLMs; the
service doesn't know *which* LLM it uses.

### Folder structure after Step 6

```
src/customer_support_ecommerce/
├── main.py                    # wiring only
├── api/
│   ├── __init__.py
│   ├── deps.py                # dependency injection
│   ├── middleware.py
│   └── routes/
│       ├── __init__.py
│       ├── chat.py
│       └── health.py
├── core/
│   ├── __init__.py, config.py, errors.py, logging.py
├── schemas/
│   ├── __init__.py
│   └── chat.py
└── services/
    ├── __init__.py
    ├── chat_service.py
    ├── prompts.py
    └── llm/
        ├── __init__.py
        ├── base.py
        ├── fake.py
        └── factory.py
```

Every folder needs an empty `__init__.py`.

### 6.1 Schemas: `schemas/chat.py`

```python
"""Request and response contracts for the chat endpoint."""

from pydantic import BaseModel, ConfigDict, Field

MAX_MESSAGE_CHARS = 4000


class ChatRequest(BaseModel):
    """What a client sends: a conversation id and the customer's message."""

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(
        min_length=1, max_length=64, description="Conversation id chosen by the client."
    )
    message: str = Field(
        min_length=1, max_length=MAX_MESSAGE_CHARS, description="The customer's message."
    )


class ChatResponse(BaseModel):
    """The answer plus metadata used for debugging and cost tracking."""

    session_id: str
    answer: str
    model: str = Field(description="Which model produced the answer.")
    prompt_version: str = Field(description="Which system prompt version was used.")
    latency_ms: int
```

| Part | Why |
| --- | --- |
| `max_length=4000` | **Our own guardrail, not a model limit** (modern LLMs take very long inputs). Caps cost per request (prevents **denial of wallet**), protects latency, limits abuse and room for hidden prompt injection. Real support messages are short. |
| `min_length=1` | Don't pay for empty messages. |
| `str_strip_whitespace=True` | Trims first, so `"   "` becomes `""` and is rejected. |
| `session_id` | Groups messages into a conversation (used for memory later). |
| `model`, `prompt_version`, `latency_ms` | Trace any answer to what produced it, and how long it took. |
| `description=` | Appears in `/docs`; the API documents itself. |

### 6.2 The interface: `services/llm/base.py`

```python
"""The interface every LLM provider implements.

Business code depends only on this interface, never on a vendor SDK, so a
provider can be swapped (Anthropic, Hugging Face, a fake for tests) by adding
one class and changing one setting.
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMResult:
    """A model's reply plus the metadata we log and return."""

    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0


class LLMClient(Protocol):
    """Anything with this async `generate` method can be used as an LLM."""

    async def generate(self, system: str, user: str) -> LLMResult:
        """Return the model's reply to one user message under a system prompt."""
        ...
```

| Concept | Explanation |
| --- | --- |
| **`Protocol`** | Describes what something *can do*, not what it *is*. Any class with a matching `async generate(system, user) -> LLMResult` counts as an `LLMClient`, **without inheriting** from it (**structural typing**, "duck typing with type checking"). |
| **Dependency Inversion** (the D in SOLID) | Business code depends on an interface, not on a vendor SDK. Enables swapping providers, fallbacks, routing and fakes. |
| `...` | The Protocol only declares the method; it never implements it. |
| `@dataclass(frozen=True)` | Auto-generates `__init__` and `__repr__`; `frozen` makes the result **immutable**. |
| Token counts | Cost = input tokens × price + output tokens × price. Recorded on every call for cost tracking. |

### 6.3 The fake: `services/llm/fake.py`

```python
"""A deterministic stand-in for a real LLM."""

from customer_support_ecommerce.services.llm.base import LLMResult


class FakeLLM:
    """No API key, no cost, no network; the same input always gives the same output."""

    model_name = "fake-llm"

    async def generate(self, system: str, user: str) -> LLMResult:
        text = f"[fake answer] You asked: {user}"
        return LLMResult(
            text=text,
            model=self.model_name,
            input_tokens=len(system.split()) + len(user.split()),
            output_tokens=len(text.split()),
        )
```

`FakeLLM` doesn't inherit from `LLMClient`: having the right method is enough.
**Deterministic** = same input, same output, so tests never randomly fail.

### 6.4 The factory: `services/llm/factory.py`

```python
"""Build the LLM client chosen in the settings."""

from customer_support_ecommerce.core.config import Settings
from customer_support_ecommerce.core.errors import LLMUnavailableError
from customer_support_ecommerce.services.llm.base import LLMClient
from customer_support_ecommerce.services.llm.fake import FakeLLM


def build_llm_client(settings: Settings) -> LLMClient:
    """Return the LLM client selected by APP_LLM_PROVIDER."""
    if settings.llm_provider == "fake":
        return FakeLLM()
    # Real providers (Anthropic, Hugging Face) are added in Phase 1.
    raise LLMUnavailableError(
        f"LLM provider '{settings.llm_provider}' is not available yet."
    )
```

**Factory pattern:** one function decides which class to create, driven by
config. An unknown provider raises `LLMUnavailableError`, which Step 5 turns
into a clean **503**.

### 6.5 Versioned prompts: `services/prompts.py`

```python
"""Versioned prompts.

Prompts are code: versioned, reviewed and tested. The version is returned in
every response and logged, so we always know which prompt produced an answer.
"""

SYSTEM_PROMPT_VERSION = "support-v0.1"

SYSTEM_PROMPT = """You are the customer support assistant for ShopKart, an online store.
Answer politely and briefly. If you do not know the answer, say so and offer to
connect the customer with a human agent. Never invent order details or policies."""
```

- A one-word prompt change can change thousands of answers; the version in every
  log line shows which change caused what.
- The prompt has the first safety instructions: admit not knowing, hand off to a
  human, never invent orders or policies (a first defence against hallucination).

### 6.6 The service: `services/chat_service.py`

```python
"""Business logic for answering a customer message.

Routes stay thin (HTTP in, HTTP out); the real work happens here, so it can be
tested without HTTP and reused later by evaluation scripts or an MCP server.
"""

import logging
import time

from customer_support_ecommerce.schemas.chat import ChatRequest, ChatResponse
from customer_support_ecommerce.services.llm.base import LLMClient
from customer_support_ecommerce.services.prompts import (
    SYSTEM_PROMPT,
    SYSTEM_PROMPT_VERSION,
)

logger = logging.getLogger(__name__)


class ChatService:
    """Answers customer messages using whichever LLM it is given."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    async def answer(self, request: ChatRequest) -> ChatResponse:
        start = time.perf_counter()
        result = await self._llm.generate(system=SYSTEM_PROMPT, user=request.message)
        latency_ms = int((time.perf_counter() - start) * 1000)

        logger.info(
            "chat_answered",
            extra={
                "fields": {
                    "session_id": request.session_id,
                    "model": result.model,
                    "prompt_version": SYSTEM_PROMPT_VERSION,
                    "input_tokens": result.input_tokens,
                    "output_tokens": result.output_tokens,
                    "latency_ms": latency_ms,
                }
            },
        )
        return ChatResponse(
            session_id=request.session_id,
            answer=result.text,
            model=result.model,
            prompt_version=SYSTEM_PROMPT_VERSION,
            latency_ms=latency_ms,
        )
```

| Part | Why |
| --- | --- |
| `__init__(self, llm: LLMClient)` | **Dependency injection:** the service is *given* its LLM. Production passes a real model; tests pass fakes. |
| `self._llm` | Underscore = private attribute. |
| `system=..., user=...` | Keyword arguments: clear, can't be swapped by mistake (both are strings). |
| `chat_answered` log line | Model, prompt version, tokens, latency per answer: raw data for cost and quality dashboards. The request id is added automatically (Step 4). |
| No HTTP code | Reusable by eval scripts, workers and the MCP server (**separation of concerns**). |

### 6.7 Dependency injection: `api/deps.py`

```python
"""Dependencies: how routes get the objects they need.

Tests replace these with `app.dependency_overrides`, so a route can run with a
fake LLM without changing the route's code.
"""

from typing import Annotated

from fastapi import Depends

from customer_support_ecommerce.core.config import Settings, get_settings
from customer_support_ecommerce.services.chat_service import ChatService
from customer_support_ecommerce.services.llm.factory import build_llm_client

SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_chat_service(settings: SettingsDep) -> ChatService:
    """Build the chat service with the configured LLM."""
    return ChatService(llm=build_llm_client(settings))


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
```

- **`Depends`:** when a route has a `ChatServiceDep` parameter, FastAPI calls
  `get_chat_service()`, which needs `SettingsDep`, so it calls `get_settings()`
  first. FastAPI resolves the whole chain.
- **`Annotated[ChatService, Depends(...)]`:** the type is `ChatService`; the way
  to get one is `Depends(get_chat_service)`. Defined once, reused in every route.
- **Tests:** `app.dependency_overrides[get_chat_service] = ...` swaps in a fake
  with no change to the route.

### 6.8 Routes

`api/routes/health.py` (moved out of `main.py`):

```python
"""Liveness and readiness endpoints."""

from fastapi import APIRouter

from customer_support_ecommerce.api.deps import SettingsDep

router = APIRouter(tags=["health"])


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready(settings: SettingsDep) -> dict[str, str]:
    return {
        "status": "ready",
        "env": settings.env,
        "llm_provider": settings.llm_provider,
    }
```

`api/routes/chat.py`:

```python
"""Chat endpoint, versioned under /v1 so the contract can change later
without breaking existing clients."""

from fastapi import APIRouter

from customer_support_ecommerce.api.deps import ChatServiceDep
from customer_support_ecommerce.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/v1", tags=["chat"])


@router.post("/chat")
async def chat(request: ChatRequest, service: ChatServiceDep) -> ChatResponse:
    return await service.answer(request)
```

| Part | Why |
| --- | --- |
| `APIRouter` | A group of related routes, added with `include_router`. |
| `prefix="/v1"` | **API versioning:** a breaking change goes to `/v2` while `/v1` keeps working. |
| `tags=[...]` | Groups endpoints in `/docs`. |
| `request: ChatRequest` | Body is validated before our code runs (bad input → 422). |
| One line of logic | **Thin route:** HTTP in, HTTP out. |

### 6.9 `main.py`: wiring only

```python
"""Application entry point."""

from fastapi import FastAPI

from customer_support_ecommerce.api.middleware import RequestContextMiddleware
from customer_support_ecommerce.api.routes import chat, health
from customer_support_ecommerce.core.config import get_settings
from customer_support_ecommerce.core.errors import register_error_handlers
from customer_support_ecommerce.core.logging import configure_logging


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    settings = get_settings()
    configure_logging(settings.log_level, settings.log_json)

    app = FastAPI(title=settings.app_name, version="0.1.0")
    app.add_middleware(RequestContextMiddleware)
    register_error_handlers(app)
    app.include_router(health.router)
    app.include_router(chat.router)
    return app


app = create_app()
```

### 6.10 Tests

`tests/test_chat.py`:

```python
from fastapi import FastAPI
from fastapi.testclient import TestClient

from customer_support_ecommerce.api.deps import get_chat_service
from customer_support_ecommerce.core.errors import LLMUnavailableError
from customer_support_ecommerce.main import create_app
from customer_support_ecommerce.services.chat_service import ChatService
from customer_support_ecommerce.services.llm.base import LLMResult
from customer_support_ecommerce.services.prompts import SYSTEM_PROMPT_VERSION


class RecordingLLM:
    """A fake LLM that remembers what it was asked."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def generate(self, system: str, user: str) -> LLMResult:
        self.calls.append((system, user))
        return LLMResult(text="Your order ships tomorrow.", model="recording-llm")


class DownLLM:
    """A fake LLM whose provider is unavailable."""

    async def generate(self, system: str, user: str) -> LLMResult:
        raise LLMUnavailableError("The model provider is not responding.")


def _app_with_llm(llm: RecordingLLM | DownLLM) -> FastAPI:
    app = create_app()
    app.dependency_overrides[get_chat_service] = lambda: ChatService(llm=llm)
    return app


def test_chat_returns_answer_with_metadata() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/v1/chat", json={"session_id": "s1", "message": "Where is my order?"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["session_id"] == "s1"
    assert "Where is my order?" in body["answer"]
    assert body["model"] == "fake-llm"
    assert body["prompt_version"] == SYSTEM_PROMPT_VERSION
    assert body["latency_ms"] >= 0


def test_chat_sends_system_prompt_and_message_to_llm() -> None:
    llm = RecordingLLM()
    client = TestClient(_app_with_llm(llm))

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "Hi"})

    assert response.json()["answer"] == "Your order ships tomorrow."
    system, user = llm.calls[0]
    assert "ShopKart" in system
    assert user == "Hi"


def test_empty_message_is_rejected() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/chat", json={"session_id": "s1", "message": ""})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_whitespace_only_message_is_rejected() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "   "})

    assert response.status_code == 422


def test_oversized_message_is_rejected() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "x" * 4001})

    assert response.status_code == 422


def test_llm_outage_returns_503() -> None:
    client = TestClient(_app_with_llm(DownLLM()))

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "Hi"})

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "llm_unavailable"
```

`tests/test_llm_factory.py`:

```python
import pytest

from customer_support_ecommerce.core.config import Settings
from customer_support_ecommerce.core.errors import LLMUnavailableError
from customer_support_ecommerce.services.llm.factory import build_llm_client
from customer_support_ecommerce.services.llm.fake import FakeLLM


def test_fake_provider_builds_fake_llm() -> None:
    settings = Settings(_env_file=None, llm_provider="fake")

    assert isinstance(build_llm_client(settings), FakeLLM)


def test_unimplemented_provider_raises_llm_unavailable() -> None:
    settings = Settings(_env_file=None, llm_provider="anthropic")

    with pytest.raises(LLMUnavailableError):
        build_llm_client(settings)
```

| Technique | Where | Why |
| --- | --- | --- |
| **Spy** (test double) | `RecordingLLM` | Proves the system prompt and the user's message are sent to the LLM: checks what went *in*. |
| **Failing fake** | `DownLLM` | Simulates a provider outage on demand. |
| `dependency_overrides` | `_app_with_llm()` | Swaps in a fake with no change to the route. |
| `Settings(..., llm_provider="fake")` | Factory tests | Settings fields can be passed directly. |
| **Boundary values** | `""`, `"   "`, 4001 chars | Bugs live at the edges of limits. |

Expected: `uv run pytest -v` → **21 passed**.

### 6.11 Try it

Start the server and use `/docs` → `POST /v1/chat` → Try it out:

```json
{"session_id": "s1", "message": "Where is my order?"}
```

Response:

```json
{"session_id": "s1", "answer": "[fake answer] You asked: Where is my order?",
 "model": "fake-llm", "prompt_version": "support-v0.1", "latency_ms": 0}
```

The terminal shows two JSON lines with the **same request id**: `chat_answered`
(model, tokens) and `request` (status, latency).

With `APP_LLM_PROVIDER=anthropic` in `.env` (then restart), the response is a 503:

```json
{"error": {"code": "llm_unavailable", "message": "LLM provider 'anthropic' is not available yet.", "request_id": "..."}}
```

### Interview questions: Step 6

**Q1. Why does `ChatService` receive an `LLMClient` instead of creating `AnthropicLLM()` itself?**

<details><summary>Model answer</summary>

So the service doesn't depend on a specific vendor. Tests inject fakes (no cost,
no network, no API key in CI, can simulate outages), and production can swap
providers, add fallbacks or route between models without changing business logic.
</details>

**Q2. Why is the route one line, with all logic in `ChatService`?**

<details><summary>Model answer</summary>

Separation of concerns. The route only handles HTTP. Business logic in the
service can be reused by other entry points (evaluation scripts, MCP server,
workers) and tested without HTTP, with no duplicated code that could drift apart.
</details>

**Q3. Why is there a 4,000-character limit on messages?**

<details><summary>Model answer</summary>

It's our own guardrail, not a model limit. It caps cost per request (prevents
denial of wallet), protects latency, limits abuse and room for hidden prompt
injection. Real support messages are short.
</details>

**Q4. Why return `prompt_version` and `model` in every response?**

<details><summary>Model answer</summary>

An LLM's answer depends on the prompt and the model as much as on the code.
Recording both lets us trace bad answers to a specific change and roll back,
compare versions in evaluation, track cost per model, and audit any answer.
</details>

**Q5. What is a Protocol, and how is it different from inheriting from a base class?**

<details><summary>Model answer</summary>

A Protocol defines an interface structurally: any class with matching methods
satisfies it, without inheriting from it. A base class (ABC) requires explicit
inheritance. Protocols keep classes decoupled, e.g. a fake or a third-party
class can satisfy the interface without knowing it exists.
</details>

---

## Step 7: Docker and GitHub Actions CI

### Goal

Package the app so it runs **identically everywhere** (Docker), and have every
push **checked automatically** (CI). This completes Phase 0.

### 7.0 First: isolate tests from the local `.env`

**Problem found:** 4 chat tests failed with 503 because `.env` still had
`APP_LLM_PROVIDER=anthropic`. App-level tests were reading the developer's
`.env`, so they would pass in CI but fail locally: not deterministic.

`tests/conftest.py`:

```python
"""Shared test setup, applied to every test automatically."""

from collections.abc import Iterator

import pytest

from customer_support_ecommerce.core.config import get_settings


@pytest.fixture(autouse=True)
def isolated_settings(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Give every test the same safe settings, whatever is in the developer's .env."""
    monkeypatch.setenv("APP_ENV", "local")
    monkeypatch.setenv("APP_LLM_PROVIDER", "fake")
    monkeypatch.setenv("APP_LOG_LEVEL", "INFO")
    monkeypatch.setenv("APP_LOG_JSON", "false")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

| Concept | Meaning |
| --- | --- |
| Environment variables beat `.env` | pydantic-settings priority: init args > env vars > `.env` > defaults. Setting env vars overrides any `.env`. |
| **Fixture** | Reusable setup/cleanup code for tests. |
| `autouse=True` | Runs for every test automatically. |
| `conftest.py` | Loaded automatically by pytest; its fixtures are shared by all tests in the folder. |
| `yield` in a fixture | Code before = setup; code after = teardown (runs even if the test fails). |
| `get_settings.cache_clear()` | `@lru_cache` would otherwise reuse the first test's settings in all tests. |

**Proof:** with `anthropic` still in `.env`, `uv run pytest -q` → **21 passed**.

**Bonus lesson:** an empty message got **503, not 422**. FastAPI resolves a
route's dependencies before reporting body validation errors, so the broken
LLM factory masked the 422. Better design (Phase 1): create the LLM client
**once at startup** (lifespan), so a bad provider fails fast.

### Docker concepts

```
Dockerfile ──docker build──▶ IMAGE ──docker run──▶ CONTAINER (running app)
(recipe)                     (packaged app,          (a running instance;
                              read-only template)     you can run many)
                                  │
                                  └──docker push──▶ REGISTRY (Docker Hub, Azure ACR)
```

| Term | Meaning |
| --- | --- |
| Dockerfile | Instructions to build an image |
| Image | Read-only package: OS files + Python + app + dependencies |
| Container | A running, isolated instance of an image |
| Layer | Each instruction's cached result |
| Registry | Storage that servers pull images from |

Container vs VM: a VM runs a whole OS (GBs, minutes); a container shares the
host kernel and packages only the app (MBs, seconds).

### 7.1 `.dockerignore`

```
# Local environment and secrets: never inside an image
.venv
.env

# Git and caches
.git
__pycache__
*.pyc
.pytest_cache
.ruff_cache
.mypy_cache

# Not needed to run the app
tests
docs
.vscode
```

### 7.2 `Dockerfile`

```dockerfile
# ---------- Stage 1: builder (has uv, builds the virtual environment) ----------
FROM python:3.12-slim AS builder

# Copy the uv binary from its official image
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv

WORKDIR /app
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0

# 1) Dependencies only: this layer is cached until pyproject.toml or uv.lock change
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --frozen --no-dev --no-install-project

# 2) Then our code: changes often, so it comes last
COPY src ./src
RUN uv sync --frozen --no-dev --no-editable


# ---------- Stage 2: runtime (small, no build tools, non-root) ----------
FROM python:3.12-slim AS runtime

RUN groupadd --system app && useradd --system --gid app --create-home app

WORKDIR /app
COPY --from=builder --chown=app:app /app/.venv /app/.venv

ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    APP_ENV=prod \
    APP_LOG_JSON=true

USER app
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]

CMD ["uvicorn", "customer_support_ecommerce.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-access-log"]
```

| Instruction | Why |
| --- | --- |
| `python:3.12-slim` | Same Python as `.python-version`; minimal base image |
| `COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/uv` | Get just the uv binary, version pinned |
| `UV_COMPILE_BYTECODE=1` | Pre-compile `.pyc` for faster startup |
| `UV_LINK_MODE=copy` | Avoid link warnings |
| `UV_PYTHON_DOWNLOADS=0` | Use the image's Python, never download another |
| Copy lock files, then `uv sync --no-install-project` | **Layer caching:** dependencies rebuild only when the lock changes |
| `--frozen` | Install exactly what `uv.lock` says; never update it |
| `--no-dev` | No pytest/ruff in production |
| `COPY src`, then `uv sync --no-editable` | Install our code as a normal package into `.venv` |
| Second `FROM` (**multi-stage**) | Runtime image gets only `.venv`: no uv, no caches, no source |
| `useradd` + `USER app` | **Least privilege:** not root |
| `PATH=/app/.venv/bin:...` | `python`/`uvicorn` = the venv's versions |
| `PYTHONUNBUFFERED=1` | Logs appear immediately (not lost on crash) |
| `APP_ENV=prod`, `APP_LOG_JSON=true` | Image defaults, overridable at run time |
| `EXPOSE 8000` | Documents the port (`-p` publishes it) |
| `HEALTHCHECK` | Docker calls `/health`; 3 failures = unhealthy |
| `--host 0.0.0.0` | Listen on all interfaces; `127.0.0.1` would be unreachable from outside the container |

**Layer caching when you change one line in `chat.py`:**

```
COPY pyproject.toml uv.lock README.md   ✓ unchanged → CACHED
RUN uv sync ... --no-install-project     ✓ CACHED (the slow step)
COPY src ./src                           ✗ changed → rebuild from here
RUN uv sync ... --no-editable            rebuilds (fast)
```

### 7.3 Build and run

```powershell
docker build -t customer-support-copilot:0.1.0 .
docker run --rm -p 8000:8000 --name copilot customer-support-copilot:0.1.0
```

| Flag | Meaning |
| --- | --- |
| `-t name:tag` | Name and version the image |
| `--rm` | Delete the container when it stops |
| `-p 8000:8000` | Port mapping: host 8000 → container 8000 |
| `--name copilot` | A name to refer to it |
| `-d` | Detached: run in the background |
| `-e KEY=value` | Set an environment variable (override settings) |

Verified results:

```
NAMES     STATUS                                     PORTS
copilot   Up Less than a second (health: starting)   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp

> docker exec copilot whoami
app
```

| Health status | Meaning |
| --- | --- |
| `health: starting` | No check has completed yet (first check after ~30 s) |
| `healthy` | Last check passed |
| `unhealthy` | 3 checks in a row failed |

- `/ready` showed `"env":"prod"`: from the image's `ENV`, not `.env`.
- `-e APP_ENV=staging` → same image, different config (12-factor).
- `-e APP_ENV=production` → container exits with the validation error (fail fast).

### 7.4 `docker-compose.yml`

```yaml
# Local stack. Later phases add services here (Postgres + pgvector, Redis, tracing).
services:
  api:
    build: .
    image: customer-support-copilot:local
    ports:
      - "8000:8000"
    env_file:
      - .env
```

`docker compose up --build` / `docker compose down`. `env_file` passes `.env`
at **run time**; it is never copied into the image.

### 7.5 `.github/workflows/ci.yml`

```yaml
name: CI

on:
  push:
    branches: [main]
  pull_request:

jobs:
  lint-and-test:
    name: Lint and test
    runs-on: ubuntu-latest
    steps:
      - name: Check out the code
        uses: actions/checkout@v5

      - name: Install uv
        uses: astral-sh/setup-uv@v6
        with:
          enable-cache: true

      - name: Install dependencies
        run: uv sync --locked

      - name: Lint
        run: uv run ruff check .

      - name: Check formatting
        run: uv run ruff format --check .

      - name: Run tests
        run: uv run pytest -v

  docker:
    name: Build and smoke-test the image
    runs-on: ubuntu-latest
    needs: lint-and-test
    steps:
      - name: Check out the code
        uses: actions/checkout@v5

      - name: Build the image
        run: docker build -t customer-support-copilot:ci .

      - name: Start the container and wait for /health
        run: |
          docker run -d --name copilot -p 8000:8000 customer-support-copilot:ci
          for attempt in $(seq 1 20); do
            if curl -fsS http://localhost:8000/health; then
              echo " -> healthy"
              exit 0
            fi
            sleep 1
          done
          echo "Container never became healthy. Logs:"
          docker logs copilot
          exit 1
```

| Part | Meaning |
| --- | --- |
| `on:` | Runs on pushes to main and on pull requests |
| `jobs:` | Each job runs on a fresh VM |
| `uses:` | A ready-made action (checkout, setup-uv) |
| `uv sync --locked` | Fails if `uv.lock` is out of date with `pyproject.toml` |
| `ruff format --check` | Fails on unformatted files without changing them |
| `needs:` | Docker job runs only if lint and tests pass |
| Smoke test | Starts the real container and polls `/health` for 20 s |
| `curl -fsS` | Fail on HTTP errors, silent, show errors |

**Result:** both jobs green ✓. README badge:

```markdown
![CI](https://github.com/<your-username>/customer_support_ecommerce/actions/workflows/ci.yml/badge.svg)
```

### Interview questions: Step 7

**Q1. Why install dependencies before copying `src/` in the Dockerfile?**

<details><summary>Model answer</summary>

Layer caching. Docker reuses a layer only if it and everything before it are
unchanged. Code changes often and dependencies rarely, so copying the lock file
first means code changes reuse the cached dependency layer and rebuilds take
seconds instead of re-downloading every package.
</details>

**Q2. Why run the container as a non-root user?**

<details><summary>Model answer</summary>

Least privilege. If the app is compromised, the attacker only gets an
unprivileged user, which limits what they can modify and makes escaping to the
host harder.
</details>

**Q3. Why is `.env` in `.dockerignore`, and how does the container get settings?**

<details><summary>Model answer</summary>

Images are pushed and shared, so a baked-in `.env` would leak secrets to anyone
who can pull the image. Configuration and secrets are injected at run time as
environment variables (`-e`, `env_file`, or a secret manager), so one image
works in every environment.
</details>

**Q4. Tests pass in CI. Why also smoke-test the container?**

<details><summary>Model answer</summary>

Tests check the code, not the package. The image could still fail to start
(missing file, wrong command or module path, missing dependency). The smoke test
runs the real container and checks `/health` before anything is deployed.
</details>

**Q5. Why does CI use `uv sync --locked`?**

<details><summary>Model answer</summary>

It fails if `uv.lock` doesn't match `pyproject.toml` (someone edited dependencies
without locking), guaranteeing that CI, Docker and developers all use the same
locked versions.
</details>

**Q6. What is a multi-stage build?**

<details><summary>Model answer</summary>

A Dockerfile with several `FROM` stages: build tools are used in an early stage
and only the built result is copied into a clean final stage. The final image is
smaller and has fewer tools an attacker could use.
</details>

**Q7. Container vs virtual machine?**

<details><summary>Model answer</summary>

A VM virtualises hardware and runs a full guest OS (heavy, slow to start). A
container shares the host's kernel and isolates processes and filesystems,
packaging only the app and its dependencies (light, starts in seconds).
</details>

---

## All mistakes and fixes

| # | Problem | Cause | Fix | Lesson |
| --- | --- | --- | --- | --- |
| 1 | `error: a value is required for '--python'` | `uv init --package --python` with no version | `uv init --package --python 3.12` | Read the error: it says what's missing. |
| 2 | No `.gitignore` after `uv init` | Folder was already a Git repo, so uv skipped it | Created `.gitignore` by hand | Check `.gitignore` before the first commit. |
| 3 | Notes written in README.md | Used README as a notepad | Wrote a proper project README | README is the project's public front page. |
| 4 | `No module named 'customer_support_ecommerce'` | Tests ran with global Python 3.10 (paths showed `Python310`) | `uv run pytest`; select `.venv` interpreter in VS Code | For "module not found", first check **which Python** runs. |
| 5 | `StarletteDeprecationWarning: install httpx2` | Starlette's TestClient now prefers httpx2 | `uv remove --dev httpx` + `uv add --dev httpx2` | Treat warnings as future errors. |
| 6 | `No module named 'customer_support_ecommerce.core'` | `core/` at project root, no `__init__.py` | Moved into `src/customer_support_ecommerce/`, added `__init__.py` | Import path mirrors folder path; check with `tree src /F`. |
| 7 | httpx2 in app dependencies | `uv add httpx2` without `--dev` | `uv remove httpx2` + `uv add --dev httpx2` | Test and lint tools always go in `--dev`. |
| 8 | 4 passed instead of 5 | Forgot the `/ready` test | Added it | Check the test **count** (`pytest -v`). |
| 9 | Imports not grouped | No blank line between third-party and own package | `uv run ruff check --fix .` | PEP 8: stdlib / third-party / own, separated. |
| 10 | "Failed to hardlink files" warning | uv cache on C:, project on D: | `UV_LINK_MODE=copy` (user environment variable) | Harmless; different drives can't hard-link. |
| 11 | Thought `Literal` was about lookup speed | Concept confusion | See Step 3.3 | `Literal` = validation (allowed values only). |
| 12 | Explained *mechanism* instead of *purpose* | Answered "gitignore" for "why not commit .env" | Answer with the reason: secrets | In interviews, "why" means purpose. |
| 13 | Thought request ids are validated to match UI/job ids | Concept confusion | See Step 4.3 | Headers are untrusted input: validate them. |
| 14 | Copied explanations word for word in quiz answers | Memorising instead of understanding | Practise saying it in own words | Interviewers test understanding. |
| 15 | Answered "why a generic 500 message" by describing what the middleware does | Answered *what* instead of *why* | Real reason: security (no leaking of secrets and internals) | For "why", imagine the system without it and say what goes wrong. |
| 16 | Explained log levels only as "normal business" | Missed the operations angle | Log levels drive alerting; errors need stack traces | Logging normal events as errors causes alert fatigue. |
| 17 | `ImportError: cannot import name 'ChatServiceDep'` (4 test files failed) | `deps.py` edited but not saved | Saved it; turned on VS Code Auto Save | "Cannot import name" = file found, content missing (check the tab for ●). Many tests failing at once = one shared broken import. |
| 18 | Thought LLMs have a 4,000-character limit | Concept confusion | Modern models take very long inputs | The limit is our guardrail: cost (denial of wallet), latency, abuse. |
| 19 | Said injection is only for swapping models | Missed the main benefit | Testability: fakes with no cost or network, simulated outages | Dependency injection = testability + flexibility. |
| 20 | No idea why routes are thin / why `prompt_version` is returned | New concepts | See Step 6 Q2 and Q4 | Separation of concerns; an LLM answer depends on prompt + model, not just code. |
| 21 | 4 chat tests failed with 503 | `.env` still had `APP_LLM_PROVIDER=anthropic`; tests read the developer's `.env` | `tests/conftest.py` autouse fixture sets all `APP_*` env vars and clears the settings cache | Tests must control all their inputs; prove it by running with a "bad" `.env`. |
| 22 | Empty message returned 503 instead of 422 | Dependencies are resolved before body validation; the broken LLM factory failed first | Planned: create the LLM client once at startup | Per-request construction hides config errors; fail fast at startup. |
| 23 | Didn't know the Step 7 quiz answers | Skimmed the explanation tables | See Step 7 interview questions | Read the "why" column of every table; it is the interview answer. |

---

## Command cheat sheet

| Task | Command |
| --- | --- |
| Install everything from the lock file | `uv sync` |
| Add an app dependency | `uv add <package>` |
| Add a dev-only tool | `uv add --dev <package>` |
| Remove a package | `uv remove <package>` (add `--dev` for dev packages) |
| Run tests (short / with names) | `uv run pytest -q` / `uv run pytest -v` |
| Run the API | `uv run uvicorn customer_support_ecommerce.main:app --reload --no-access-log` |
| Lint and auto-fix / format | `uv run ruff check --fix .` / `uv run ruff format .` |
| Which Python is running? | `uv run python -c "import sys; print(sys.executable)"` |
| Show folder tree (Windows) | `tree src /F` |
| Show a file's saved contents (PowerShell) | `Get-Content <path>` |
| Build a Docker image | `docker build -t customer-support-copilot:0.1.0 .` |
| Run a container | `docker run --rm -p 8000:8000 --name copilot customer-support-copilot:0.1.0` |
| Run in the background | add `-d` |
| Running containers (compact) | `docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"` |
| Run a command in a container | `docker exec copilot whoami` |
| Container logs / stop | `docker logs copilot` / `docker stop copilot` |
| Check an image's health check | `docker inspect --format "{{json .Config.Healthcheck}}" <image>` |
| Start / stop the compose stack | `docker compose up --build` / `docker compose down` |
| Move a folder (PowerShell) | `Move-Item <from> <to>` |
| Create an empty file (PowerShell) | `New-Item <path> -ItemType File` |
| Copy a file (PowerShell) | `Copy-Item .env.example .env` |
| Check what Git will commit | `git status` |
| Commit and push | `git add .` → `git commit -m "feat: ..."` → `git push` |

---

## Interview talking points

- "I use **uv** with a committed **lock file**, so local, CI and Docker builds are reproducible."
- "The service uses an **application factory**, so every test gets a fresh app."
- "Configuration follows **12-factor**: typed settings from environment variables,
  validated at startup so a bad config **fails fast**. Secrets never touch Git."
- "There are separate **liveness and readiness** endpoints for the orchestrator."
- "Logs are **structured JSON** with a **request id** on every line, returned to the
  client in `X-Request-ID`, so any single request can be traced end to end.
  Incoming ids are validated because headers are untrusted input."
- "Every error uses **one format** with a stable `code`, a message and the request id.
  Expected errors are handled by exception handlers; bugs are caught in middleware,
  logged with full stack traces and returned as a **generic 500**, so internals never
  leak. A test proves a secret in an exception message never reaches the client."
- "The chat service depends on an **`LLMClient` Protocol**, not a vendor SDK. Tests
  inject fakes (a spy that records calls, a fake that simulates an outage), and adding
  Claude or a Hugging Face model is one new class plus a config change. Routes are
  thin; logic lives in services so evaluation scripts and the MCP server can reuse it."
- "Every response and log line carries the **model and prompt version**, because an
  LLM answer depends on those as much as on the code."
- "The app ships as a **multi-stage Docker image**: dependencies cached in their own
  layer, no build tools in the final image, runs as a **non-root user**, has a
  **health check**, and gets configuration at run time, never baked-in secrets."
- "**CI** on every push: lint, format check, 21 tests with `uv sync --locked`, then
  builds the image and **smoke-tests** the running container's `/health`."
- "Tests are **isolated from local configuration** with an autouse pytest fixture,
  so they give the same result on any laptop and in CI."
- "I hit **environment drift**: tests ran under a global Python. I fixed it by always
  running through `uv run` and pinning Python with `.python-version`."
