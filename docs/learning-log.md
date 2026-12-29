# Learning log

What was built in each step, why it was done that way, and what went wrong.

---

## Step 1: Tools and repository

### What we did

1. Installed **uv** and checked it with `uv --version`.
2. Created the project with `uv init --package --python 3.12`.
3. Added dependencies:
   - `uv add fastapi "uvicorn[standard]"` (app dependencies)
   - `uv add --dev pytest httpx2 ruff` (development-only tools)
4. Cleaned the starter code: emptied `__init__.py` to a docstring and removed
   `[project.scripts]` from `pyproject.toml`.
5. Added a `.gitignore`, wrote a proper README and pushed to GitHub.

### What we learned

| Concept | Why it matters |
| --- | --- |
| **uv** | One tool replacing pip, venv and pip-tools. Fast, and it writes a lock file. |
| **`pyproject.toml`** | The single place that describes the project and its dependencies. |
| **`uv.lock`** | Records the exact version of every package, so a laptop, CI and Docker all install the same thing (reproducible builds). Commit it. |
| **`.venv`** | The project's private Python environment. Never commit it. |
| **App vs dev dependencies** | `uv add` for what the app needs to run; `uv add --dev` for tools only developers need (tests, linters). Production images stay smaller. |
| **src layout** | Code lives in `src/`, so tests import the installed package, catching packaging mistakes early. |
| **Package name vs project name** | The import name uses underscores (`customer_support_ecommerce`); the project name in `pyproject.toml` uses hyphens (`customer-support-ecommerce`). Python imports cannot contain hyphens. |
| **`.gitignore`** | Keeps the virtual environment, caches and secrets (`.env`) out of Git. Check it before the first commit. |
| **Conventional Commits** | Messages like `feat:`, `fix:`, `chore:`, `test:`, `docs:` make the history readable. |

---

## Step 2: First endpoint and first test

### What we did

- Wrote `src/customer_support_ecommerce/main.py` with an **application factory**
  (`create_app()`) and a `GET /health` endpoint.
- Wrote `tests/test_health.py` using FastAPI's `TestClient`.
- Ran the server with Uvicorn and explored the generated docs at `/docs`.

### What we learned

| Concept | Why it matters |
| --- | --- |
| **Application factory** | `create_app()` builds a fresh app each time, so tests never share hidden global state. |
| **Health (liveness) endpoint** | Docker, Kubernetes and load balancers call `/health` to check the process is alive and restart it if not. |
| **Type hints** (`-> dict[str, str]`) | FastAPI uses them to document responses; type checkers use them to catch bugs. |
| **`uvicorn module:variable --reload`** | Runs the app; `--reload` restarts on file changes (development only). |
| **`/docs`** | FastAPI generates interactive OpenAPI documentation for free. |
| **`TestClient`** | Calls the app in memory: no server, no network, fast tests. |
| **Arrange → Act → Assert** | The standard shape of a test: set up, do one thing, check the result. |
| **Ruff** | Lints (finds bugs and style issues) and formats code in one tool. |

---

## Step 3: Configuration from environment variables

### What we did
- Added `pydantic-settings` and a typed `Settings` class in `core/config.py`.
- Settings come from `APP_*` environment variables, or a local `.env` file.
- Added a `/ready` endpoint that reports the environment and LLM provider.
- Added `.env.example` (committed) and `.env` (git-ignored).
- Wrote tests for defaults, environment overrides and invalid values.

### What we learned
| Concept | Why it matters |
| --- | --- |
| **12-factor config** | Config and secrets live in the environment, not in code, so the same code runs locally, in CI and in production. |
| **`env_prefix="APP_"`** | Avoids clashes with other programs' variables. |
| **`Literal[...]` types** | Only allowed values pass; a typo like `production` fails at startup (**fail fast**). |
| **Safe defaults** | The app and tests run with no setup (`fake` LLM, `local` env). |
| **`@lru_cache` on `get_settings()`** | The environment is read once and the same object is reused. |
| **`.env` vs `.env.example`** | `.env.example` documents settings and is committed; `.env` holds real values and keys and is never committed. |
| **Liveness vs readiness** | `/health`: is it alive (restart if not)? `/ready`: can it serve traffic (stop routing if not)? |
| **`monkeypatch`** | Sets environment variables for one test only, then restores them. |
| **`Settings(_env_file=None)`** | Tests ignore the developer's personal `.env`, so results are the same on every machine. |
| **`pytest.raises`** | Asserts that an error *does* happen. |
| **`pytest -v`** | Lists every test by name; check the count, not only that nothing failed. |

---

## Problems we hit and how we fixed them

| Problem | Cause | Fix | Lesson |
| --- | --- | --- | --- |
| `error: a value is required for '--python'` | Ran `uv init --package --python` with no version | `uv init --package --python 3.12` | Read the error message: it says exactly what's missing. |
| No `.gitignore` after `uv init` | The folder was already a Git repo (cloned from GitHub), so uv skipped creating one | Created `.gitignore` by hand | Always check `.gitignore` before the first commit. |
| Notes written in README.md | Used the README as a notepad | Replaced it with a proper project README | The README is the project's public front page. |
| `ModuleNotFoundError: No module named 'customer_support_ecommerce'` | Tests ran with the global Python 3.10 instead of the project's `.venv` (the traceback paths showed `Python310`) | Always use `uv run pytest`; select `.venv` as the VS Code interpreter | For "module not found" on your own package, first check **which Python** is running. |
| `StarletteDeprecationWarning: ... install httpx2 instead` | Starlette's TestClient now prefers httpx2 | `uv remove --dev httpx` then `uv add --dev httpx2` | Treat warnings as future errors; keep test output clean. |
| `No module named 'customer_support_ecommerce.core'` | `core/` created at the project root, without `__init__.py` | Moved it into `src/customer_support_ecommerce/` and added `__init__.py` | The import path mirrors the folder path; check with `tree src /F`. |
| `uv add httpx2` put it in app dependencies | Forgot `--dev` | `uv remove httpx2` + `uv add --dev httpx2` | Test and lint tools always go in `--dev`. |
| 4 passed instead of 5 | Forgot to add the `/ready` test | Added `test_ready_reports_environment` | Check the number of tests, not just "no failures". |

---

## Command cheat sheet

| Task | Command |
| --- | --- |
| Install everything from the lock file | `uv sync` |
| Add an app dependency | `uv add <package>` |
| Add a dev-only tool | `uv add --dev <package>` |
| Remove a package | `uv remove <package>` |
| Run tests | `uv run pytest -q` |
| Run the API | `uv run uvicorn customer_support_ecommerce.main:app --reload` |
| Lint / format | `uv run ruff check .` / `uv run ruff format .` |
| Which Python is running? | `uv run python -c "import sys; print(sys.executable)"` |
| Commit and push | `git add .` → `git commit -m "feat: ..."` → `git push` |

---

## Interview talking points so far

- "I use **uv** with a committed **lock file**, so local, CI and Docker builds are reproducible."
- "The service uses an **application factory**, so every test gets a fresh app."
- "There's a **liveness endpoint** from day one, because orchestrators need it to restart unhealthy containers."
- "I hit environment drift: tests ran under a global Python. I fixed it by always running through `uv run` and pinning Python with `.python-version`."
