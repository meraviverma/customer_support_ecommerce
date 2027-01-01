# Customer Support Copilot (E-commerce)

An AI customer support assistant for an online store. It answers policy questions,
looks up orders and takes actions with human approval. It is built to production
standards: tests, evaluation, guardrails, observability and CI.

> **Status:** Phase 0, service skeleton. A FastAPI service with a health endpoint
> and tests. The AI features are added phase by phase (see the roadmap below).

## Tech stack

| Area | Tool |
| --- | --- |
| Language | Python 3.12 |
| Project and dependency management | [uv](https://docs.astral.sh/uv/) |
| Web framework | FastAPI, served by Uvicorn |
| Testing | pytest, FastAPI `TestClient` (with httpx2) |
| Linting and formatting | Ruff |

## Getting started

### Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/) installed (`uv --version` should work)
- Git

uv installs the correct Python version (3.12) for you if it is missing.

### 1. Clone and install

```bash
git clone https://github.com/<your-username>/customer_support_ecommerce.git
cd customer_support_ecommerce
uv sync
```

`uv sync` creates a `.venv` folder and installs the exact package versions
recorded in `uv.lock`, including the development tools.

### 2. Run the tests

```bash
uv run pytest -q
```

Expected output:

```
.                                                              [100%]
1 passed in 0.35s
```

### 3. Start the API

```bash
uv run uvicorn customer_support_ecommerce.main:app --reload
```

Then open:

- http://127.0.0.1:8000/health, which returns `{"status":"ok"}`
- http://127.0.0.1:8000/docs, the interactive API documentation

Stop the server with `Ctrl+C`.

### 4. Lint and format

```bash
uv run ruff check .
uv run ruff format .
```

> Always run commands with `uv run ...` so they use the project's `.venv`,
> not a Python installed elsewhere on your machine.

## Project structure

```
customer_support_ecommerce/
├── src/
│   └── customer_support_ecommerce/
│       ├── __init__.py
│       └── main.py          # app factory and /health endpoint
├── tests/
│   └── test_health.py       # API tests
├── docs/
│   └── learning-log.md      # what was built in each step, and why
├── .gitignore
├── .python-version          # pins Python 3.12
├── pyproject.toml           # project metadata and dependencies
├── uv.lock                  # exact versions of every package (committed)
└── README.md
```

## API

| Method | Path | Description |
| --- | --- | --- |
| GET | `/health` | Liveness check: is the service running? |

## Roadmap

| Phase | Capability |
| --- | --- |
| 0 | Service skeleton: health endpoint, tests, config, logging, errors, Docker, CI (in progress) |
| 1 | Real LLMs (Anthropic, Hugging Face) and a policy FAQ bot (basic RAG) |
| 2 | Advanced retrieval: hybrid search, re-ranking, citations |
| 3 | Evaluation: golden test set, LLM judge, quality gate in CI |
| 4 | Guardrails: prompt injection, PII, off-topic, grounding checks |
| 5 | LLMOps: streaming, caching, model routing, tracing, cost tracking |
| 6 | Tools: order lookup, shipment status, structured outputs |
| 7 | LangGraph agent: intent routing, refunds with human approval, memory |
| 8 | MCP server for orders and the knowledge base |
| 9 | Multi-agent specialists and long-term memory |
| 10 | Analytics agent for support managers (text-to-SQL) |
| 11 | Knowledge graph of customers, orders and issues (GraphRAG) |
| 12 | Multimodal: photos of damaged products, invoices |
| 13 | Fine-tuned small intent classifier vs LLM routing |
| 14 | Cloud deployment, gateway, monitoring, infrastructure as code |


src/customer_support_ecommerce/
├── main.py
├── api/
│   ├── __init__.py
│   ├── deps.py                ← NEW: dependency injection
│   ├── middleware.py
│   └── routes/                ← NEW folder
│       ├── __init__.py
│       ├── chat.py
│       └── health.py          ← /health and /ready move here
├── core/
│   ├── __init__.py, config.py, errors.py, logging.py
├── schemas/                   ← NEW folder
│   ├── __init__.py
│   └── chat.py
└── services/                  ← NEW folder
    ├── __init__.py
    ├── chat_service.py
    ├── prompts.py
    └── llm/                   ← NEW folder
        ├── __init__.py
        ├── base.py
        ├── fake.py
        └── factory.py