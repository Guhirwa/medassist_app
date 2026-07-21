"""Pydantic request/response schemas.

Defines the API-facing data shapes for session management endpoints.
Chat request/response schemas belong to a later phase, once the /chat
endpoint is built.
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
