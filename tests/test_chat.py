from fastapi import FastAPI
from fastapi.testclient import TestClient

from customer_support_ecommerce.api.deps import get_chat_service
from customer_support_ecommerce.core.errors import LLMUnavailableError
from customer_support_ecommerce.main import create_app
from customer_support_ecommerce.services.chat_service import ChatService
from customer_support_ecommerce.services.llm.base import LLMResult
from customer_support_ecommerce.services.prompts import SYSTEM_PROMPT_VERSION


class RecordingLLM:
    """A fake LLM that remembers what it was asked."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def generate(self, system: str, user: str) -> LLMResult:
        self.calls.append((system, user))
        return LLMResult(text="Your order ships tomorrow.", model="recording-llm")


class DownLLM:
    """A fake LLM whose provider is unavailable."""

    async def generate(self, system: str, user: str) -> LLMResult:
        raise LLMUnavailableError("The model provider is not responding.")


def _app_with_llm(llm: RecordingLLM | DownLLM) -> FastAPI:
    app = create_app()
    app.dependency_overrides[get_chat_service] = lambda: ChatService(llm=llm)
    return app


def test_chat_returns_answer_with_metadata() -> None:
    client = TestClient(create_app())

    response = client.post(
        "/v1/chat", json={"session_id": "s1", "message": "Where is my order?"}
    )

    assert response.status_code == 200
    body = response.json()
    assert body["session_id"] == "s1"
    assert "Where is my order?" in body["answer"]
    assert body["model"] == "fake-llm"
    assert body["prompt_version"] == SYSTEM_PROMPT_VERSION
    assert body["latency_ms"] >= 0


def test_chat_sends_system_prompt_and_message_to_llm() -> None:
    llm = RecordingLLM()
    client = TestClient(_app_with_llm(llm))

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "Hi"})

    assert response.json()["answer"] == "Your order ships tomorrow."
    system, user = llm.calls[0]
    assert "ShopKart" in system
    assert user == "Hi"


def test_empty_message_is_rejected() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/chat", json={"session_id": "s1", "message": ""})

    assert response.status_code == 422
    assert response.json()["error"]["code"] == "validation_error"


def test_whitespace_only_message_is_rejected() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "   "})

    assert response.status_code == 422


def test_oversized_message_is_rejected() -> None:
    client = TestClient(create_app())

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "x" * 4001})

    assert response.status_code == 422


def test_llm_outage_returns_503() -> None:
    client = TestClient(_app_with_llm(DownLLM()))

    response = client.post("/v1/chat", json={"session_id": "s1", "message": "Hi"})

    assert response.status_code == 503
    assert response.json()["error"]["code"] == "llm_unavailable"
