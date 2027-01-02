"""The interface every LLM provider implements.

Business code depends only on this interface, never on a vendor SDK, so a
provider can be swapped (Anthropic, Hugging Face, a fake for tests) by adding
one class and changing one setting.
"""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class LLMResult:
    """A model's reply plus the metadata we log and return."""

    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0


class LLMClient(Protocol):
    """Anything with this async `generate` method can be used as an LLM."""

    async def generate(self, system: str, user: str) -> LLMResult:
        """Return the model's reply to one user message under a system prompt."""
        ...
