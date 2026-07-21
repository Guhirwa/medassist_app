"""FastAPI application entrypoint.

Creates the FastAPI app instance, initializes the Anthropic client from
``app.config.settings``, and defines the health check and session
management endpoints. The /chat endpoint and system prompt logic are
added in a later phase.
"""

from anthropic import Anthropic
from fastapi import FastAPI, HTTPException

from app.config import settings
from app.models import HistoryResponse, NewSessionResponse
from app.session_store import SessionNotFoundError, session_store

client = Anthropic(api_key=settings.anthropic_api_key)

app = FastAPI(title="MedAssist")


@app.get("/health")
def health():
    """Report basic liveness of the API.

    Returns:
        dict: A JSON-serializable status payload, e.g. ``{"status": "ok"}``,
        confirming the server process is up and able to handle requests.
    """
    return {"status": "ok"}


@app.post("/sessions", response_model=NewSessionResponse)
def create_session():
    """Create a new, empty conversation session.

    Returns:
        NewSessionResponse: The new session's session_id and a
        confirmation message.
    """
    session_id = session_store.create_session()
    return NewSessionResponse(
        session_id=session_id, message="Session created."
    )


@app.get("/sessions/{session_id}/history", response_model=HistoryResponse)
def get_session_history(session_id: str):
    """Fetch a session's conversation history.

    Parameters:
        session_id (str): The session_id to look up.

    Returns:
        HistoryResponse: The session_id and its ordered message history.

    Raises:
        HTTPException: 404 if no session exists with this session_id.
    """
    try:
        session = session_store.get_session(session_id)
    except SessionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return HistoryResponse(
        session_id=session["session_id"], history=session["messages"]
    )


@app.delete("/sessions/{session_id}")
def delete_session(session_id: str):
    """Reset a session's history back to empty.

    Parameters:
        session_id (str): The session_id to reset.

    Returns:
        dict: A confirmation message.

    Raises:
        HTTPException: 404 if no session exists with this session_id.
    """
    try:
        session_store.reset_session(session_id)
    except SessionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return {"session_id": session_id, "message": "Session reset."}
