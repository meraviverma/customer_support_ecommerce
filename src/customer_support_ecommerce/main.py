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
