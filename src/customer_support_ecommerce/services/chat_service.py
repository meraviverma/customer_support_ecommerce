"""Business logic for answering a customer message.

Routes stay thin (HTTP in, HTTP out); the real work happens here, so it can be
tested without HTTP and reused later by evaluation scripts or an MCP server.
"""

import logging
import time

from customer_support_ecommerce.schemas.chat import ChatRequest, ChatResponse
from customer_support_ecommerce.services.llm.base import LLMClient
from customer_support_ecommerce.services.prompts import (
    SYSTEM_PROMPT,
    SYSTEM_PROMPT_VERSION,
)

logger = logging.getLogger(__name__)


class ChatService:
    """Answers customer messages using whichever LLM it is given."""

    def __init__(self, llm: LLMClient) -> None:
        self._llm = llm

    async def answer(self, request: ChatRequest) -> ChatResponse:
        start = time.perf_counter()
        result = await self._llm.generate(system=SYSTEM_PROMPT, user=request.message)
        latency_ms = int((time.perf_counter() - start) * 1000)

        logger.info(
            "chat_answered",
            extra={
                "fields": {
                    "session_id": request.session_id,
                    "model": result.model,
                    "prompt_version": SYSTEM_PROMPT_VERSION,
                    "input_tokens": result.input_tokens,
                    "output_tokens": result.output_tokens,
                    "latency_ms": latency_ms,
                }
            },
        )
        return ChatResponse(
            session_id=request.session_id,
            answer=result.text,
            model=result.model,
            prompt_version=SYSTEM_PROMPT_VERSION,
            latency_ms=latency_ms,
        )
