import pytest

from customer_support_ecommerce.core.config import Settings
from customer_support_ecommerce.core.errors import LLMUnavailableError
from customer_support_ecommerce.services.llm.factory import build_llm_client
from customer_support_ecommerce.services.llm.fake import FakeLLM


def test_fake_provider_builds_fake_llm() -> None:
    settings = Settings(_env_file=None, llm_provider="fake")

    assert isinstance(build_llm_client(settings), FakeLLM)


def test_unimplemented_provider_raises_llm_unavailable() -> None:
    settings = Settings(_env_file=None, llm_provider="anthropic")

    with pytest.raises(LLMUnavailableError):
        build_llm_client(settings)
