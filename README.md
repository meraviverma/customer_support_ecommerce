# Customer Support Copilot (E-commerce)

An AI customer support assistant for an online store: answers policy questions,
looks up orders and takes actions with human approval. Built to production
standards: tests, evaluation, guardrails, observability and CI.

> Status: Phase 0, service skeleton (in progress).

## Quick start

    uv sync
    uv run pytest
    uv run uvicorn customer_support_ecommerce.main:app --reload

Then open http://127.0.0.1:8000/docs