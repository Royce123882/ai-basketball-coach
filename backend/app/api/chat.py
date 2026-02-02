"""Chat endpoint for the AI basketball coach assistant.

Provides a conversational interface powered by OpenAI's chat completions API,
allowing users to ask basketball-related questions and receive coaching advice.
"""

import logging

import openai
from app.config import get_settings
from app.constants import (
    CHAT_MAX_COMPLETION_TOKENS,
    CHAT_MAX_HISTORY_MESSAGES,
    CHAT_MODEL,
    CHAT_PROMPT,
    CHAT_TEMPERATURE,
)
from app.schemas.chat import ChatRequest, ChatResponse
from fastapi import APIRouter, HTTPException

logger = logging.getLogger(__name__)

router = APIRouter()

@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Handle a chat message and return an AI-generated coaching response.

    Builds a conversation from the system prompt, recent chat history, and the
    user's new message, then forwards it to the OpenAI API.

    Args:
        request: The chat request containing the user's message and optional
            conversation history.

    Returns:
        A ChatResponse with the assistant's reply.

    Raises:
        HTTPException: If the API key is missing (500) or the OpenAI call fails (500).
    """
    settings = get_settings()

    if not settings.openai_api_key:
        raise HTTPException(status_code=500, detail="OpenAI API key not configured")

    client = openai.OpenAI(api_key=settings.openai_api_key)

    messages = [{"role": "system", "content": CHAT_PROMPT}]

    if request.history:
        for msg in request.history[-CHAT_MAX_HISTORY_MESSAGES:]:
            messages.append({"role": msg.role, "content": msg.content})

    messages.append({"role": "user", "content": request.message})

    try:
        response = client.chat.completions.create(
            model=CHAT_MODEL,
            messages=messages,
            max_completion_tokens=CHAT_MAX_COMPLETION_TOKENS,
            temperature=CHAT_TEMPERATURE,
        )
        reply = response.choices[0].message.content or "Sorry, I couldn't generate a response."
        return ChatResponse(reply=reply)
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate response")
