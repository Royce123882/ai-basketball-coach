from typing import List, Optional

from pydantic import BaseModel


class ChatMessage(BaseModel):
    """A single message in a chat conversation.

    Attributes:
        role: The sender of the message, either "user" or "assistant".
        content: The text content of the message.
    """

    role: str
    content: str


class ChatRequest(BaseModel):
    """Incoming request payload for the chat endpoint.

    Attributes:
        message: The user's new message to send to the assistant.
        history: Optional list of prior messages for conversational context.
    """

    message: str
    history: Optional[List[ChatMessage]] = None


class ChatResponse(BaseModel):
    """Response payload returned by the chat endpoint.

    Attributes:
        reply: The assistant's generated reply text.
    """

    reply: str
