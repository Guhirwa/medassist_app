"""Claude API call logic for the /chat endpoint.

Wires together app.session_store (conversation history) and
app.config.settings (Anthropic credentials/model settings) to send a
user message to Claude and record the exchange in session state. Kept
separate from app.main so the HTTP layer stays free of API-call details.
"""

from anthropic import Anthropic

from app.config import settings
from app.session_store import session_store
from app.system_prompt import SYSTEM_PROMPT

client = Anthropic(api_key=settings.anthropic_api_key)


class ChatServiceError(Exception):
    """Raised when the Anthropic API call fails for a chat turn.

    Attributes:
        session_id (str): The session_id the failed turn belongs to.
        original_error (Exception): The underlying exception raised by
            the Anthropic SDK.
    """

    def __init__(self, session_id: str, original_error: Exception):
        """Initialize the error with context about the failed call.

        Parameters:
            session_id (str): The session_id the failed turn belongs to.
            original_error (Exception): The underlying exception raised
                by the Anthropic SDK.
        """
        self.session_id = session_id
        self.original_error = original_error
        super().__init__(
            f"Anthropic API call failed for session {session_id!r}: "
            f"{original_error}"
        )


def send_message(session_id: str, user_message: str):
    """Send a user message to Claude and record the exchange.

    Appends the user message to the session's history, calls the
    Anthropic client with the full history plus the MedAssist system
    prompt (using the model/max_tokens from app.config.settings),
    appends the assistant's reply to history, and returns the reply
    alongside the session's updated turn_count.

    If the Anthropic call fails, or succeeds but yields no text content,
    the user message appended at the start of this call is rolled back,
    leaving the session exactly as it was before the call.

    Parameters:
        session_id (str): The session_id to send the message within.
        user_message (str): The user's message text.

    Returns:
        tuple[str, int]: The assistant's reply text and the session's
        updated turn_count.

    Raises:
        SessionNotFoundError: If no session exists with this session_id
            (propagated from app.session_store).
        ChatServiceError: If the Anthropic API call fails, or if it
            succeeds but the response contains no text content.
    """
    session_store.append_message(session_id, "user", user_message)
    session = session_store.get_session(session_id)

    try:
        response = client.messages.create(
            model=settings.model_name,
            max_tokens=settings.max_tokens,
            system=SYSTEM_PROMPT,
            messages=session["messages"],
        )
    except Exception as exc:
        session["messages"].pop()
        session["turn_count"] -= 1
        raise ChatServiceError(session_id, exc) from exc

    reply_text = "".join(
        block.text for block in response.content if block.type == "text"
    )

    if not reply_text:
        session["messages"].pop()
        session["turn_count"] -= 1
        raise ChatServiceError(
            session_id,
            ValueError("Claude response contained no text content"),
        )

    session_store.append_message(session_id, "assistant", reply_text)
    updated_session = session_store.get_session(session_id)

    return reply_text, updated_session["turn_count"]
