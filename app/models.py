"""Pydantic request/response schemas.

Defines the API-facing data shapes for session management and chat
endpoints.
"""

from typing import Any, Dict, List

from pydantic import BaseModel


class NewSessionResponse(BaseModel):
    """Response returned after creating a new session.

    Attributes:
        session_id (str): Unique identifier for the newly created session.
        message (str): Human-readable confirmation message.
    """

    session_id: str
    message: str


class HistoryResponse(BaseModel):
    """Response returned when fetching a session's conversation history.

    Attributes:
        session_id (str): Unique identifier for the session.
        history (List[Dict[str, Any]]): Ordered list of messages in the
            session, each a dict with "role" and "content" keys matching
            the Anthropic messages format.
    """

    session_id: str
    history: List[Dict[str, Any]]


class ChatRequest(BaseModel):
    """Request body for sending a chat message within a session.

    Attributes:
        session_id (str): The session_id to send the message to.
        message (str): The user's message text.
    """

    session_id: str
    message: str


class ChatResponse(BaseModel):
    """Response returned after Claude replies to a chat message.

    Attributes:
        session_id (str): The session_id the reply belongs to.
        reply (str): The assistant's reply text.
        turn_count (int): The session's updated turn_count after this
            exchange.
    """

    session_id: str
    reply: str
    turn_count: int
