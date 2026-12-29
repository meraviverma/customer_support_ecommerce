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