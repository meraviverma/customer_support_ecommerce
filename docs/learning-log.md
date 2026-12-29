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
- "I hit **environment drift**: tests ran under a global Python. I fixed it by always
  running through `uv run` and pinning Python with `.python-version`."
