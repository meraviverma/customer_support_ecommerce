"""Dependencies: how routes get the objects they need.

Tests replace these with `app.dependency_overrides`, so a route can run with a
fake LLM without changing the route's code.
"""

from typing import Annotated

from fastapi import Depends

from customer_support_ecommerce.core.config import Settings, get_settings
from customer_support_ecommerce.services.chat_service import ChatService
from customer_support_ecommerce.services.llm.factory import build_llm_client

SettingsDep = Annotated[Settings, Depends(get_settings)]


def get_chat_service(settings: SettingsDep) -> ChatService:
    """Build the chat service with the configured LLM."""
    return ChatService(llm=build_llm_client(settings))


ChatServiceDep = Annotated[ChatService, Depends(get_chat_service)]
