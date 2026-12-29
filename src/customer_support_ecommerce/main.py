"""Application entry point."""

from fastapi import FastAPI

from customer_support_ecommerce.core.config import get_settings


def create_app() -> FastAPI:
    """Build and return the FastAPI application."""
    settings = get_settings()
    app = FastAPI(title="Support Copilot API", version="0.1.0")

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/ready")
    async def ready() -> dict[str, str]:
        return {"status":"ready","env": settings.env, "llm_provider": settings.llm_provider}

    return app


app = create_app()