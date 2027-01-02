"""Request and response contracts for the chat endpoint."""

from pydantic import BaseModel, ConfigDict, Field

MAX_MESSAGE_CHARS = 4000


class ChatRequest(BaseModel):
    """What a client sends: a conversation id and the customer's message."""

    model_config = ConfigDict(str_strip_whitespace=True)

    session_id: str = Field(
        min_length=1, max_length=64, description="Conversation id chosen by the client."
    )
    message: str = Field(
        min_length=1,
        max_length=MAX_MESSAGE_CHARS,
        description="The customer's message.",
    )


class ChatResponse(BaseModel):
    """The answer plus metadata used for debugging and cost tracking."""

    session_id: str
    answer: str
    model: str = Field(description="Which model produced the answer.")
    prompt_version: str = Field(description="Which system prompt version was used.")
    latency_ms: int
