"""A deterministic stand-in for a real LLM."""

from customer_support_ecommerce.services.llm.base import LLMResult


class FakeLLM:
    """No API key, no cost, no network; the same input always gives the same output."""

    model_name = "fake-llm"

    async def generate(self, system: str, user: str) -> LLMResult:
        text = f"[fake answer] You asked: {user}"
        return LLMResult(
            text=text,
            model=self.model_name,
            input_tokens=len(system.split()) + len(user.split()),
            output_tokens=len(text.split()),
        )
