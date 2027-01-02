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
