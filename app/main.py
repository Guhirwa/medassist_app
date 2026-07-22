"""FastAPI application entrypoint.

Creates the FastAPI app instance and defines the health check, session
management, and chat endpoints. Anthropic API call logic lives in
app.chat_service, kept separate from this HTTP layer.
"""

from fastapi import FastAPI, HTTPException

from app.chat_service import ChatServiceError, send_message
from app.models import ChatRequest, ChatResponse, HistoryResponse, NewSessionResponse
from app.session_store import SessionNotFoundError, session_store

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


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Send a chat message within a session and get Claude's reply.

    Parameters:
        request (ChatRequest): The target session_id and the user's
            message text.

    Returns:
        ChatResponse: The session_id, Claude's reply text, and the
        session's updated turn_count.

    Raises:
        HTTPException: 404 if no session exists with this session_id.
        HTTPException: 502 if the Anthropic API call fails.
    """
    try:
        reply, turn_count = send_message(request.session_id, request.message)
    except SessionNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ChatServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return ChatResponse(
        session_id=request.session_id, reply=reply, turn_count=turn_count
    )
