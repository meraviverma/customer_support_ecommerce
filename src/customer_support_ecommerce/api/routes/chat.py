"""Chat endpoint, versioned under /v1 so the contract can change later
without breaking existing clients."""

from fastapi import APIRouter

from customer_support_ecommerce.api.deps import ChatServiceDep
from customer_support_ecommerce.schemas.chat import ChatRequest, ChatResponse

router = APIRouter(prefix="/v1", tags=["chat"])


@router.post("/chat")
async def chat(request: ChatRequest, service: ChatServiceDep) -> ChatResponse:
    return await service.answer(request)
