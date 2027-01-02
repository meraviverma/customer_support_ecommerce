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
