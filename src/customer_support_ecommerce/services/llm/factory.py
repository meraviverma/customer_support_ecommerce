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
