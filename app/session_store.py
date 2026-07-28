"""In-memory conversation session storage.

Holds per-session message history and metadata (created_at, last_active,
turn_count) keyed by a UUID session_id. This is a process-local, in-memory
store: it resets whenever the server restarts and does not scale across
multiple server instances/workers. In a real deployment, swap this out
for a shared backing store (e.g. Redis or a database) so session state
survives restarts and is visible across all instances.
"""

import uuid
from datetime import datetime
from typing import Any, Dict, List


class SessionNotFoundError(Exception):
    """Raised when a lookup is made for a session_id that doesn't exist.

    Attributes:
        session_id (str): The session_id that was not found.
    """

    def __init__(self, session_id: str):
        """Initialize the error with the missing session_id.

        Parameters:
            session_id (str): The session_id that was not found.
        """
        self.session_id = session_id
        super().__init__(f"Session not found: {session_id!r}")


class SessionStore:
    """In-memory store for conversation sessions.

    Each session is a dict with the following shape:
        {
            "session_id": str,
            "messages": List[Dict[str, Any]],  # {"role": ..., "content": ...}
            "created_at": datetime,
            "last_active": datetime,
            "turn_count": int,
        }

    NOTE: state lives entirely in the ``_sessions`` dict in process memory.
    Swap this class for a Redis- or database-backed implementation before
    running with multiple server instances/workers, or before relying on
    sessions surviving a server restart.
    """

    def __init__(self):
        """Initialize an empty in-memory session store."""
        self._sessions: Dict[str, Dict[str, Any]] = {}

    def create_session(self) -> str:
        """Create a new, empty conversation session.

        Returns:
            str: The newly generated unique session_id.
        """
        session_id = str(uuid.uuid4())
        now = datetime.now()
        self._sessions[session_id] = {
            "session_id": session_id,
            "messages": [],
            "created_at": now,
            "last_active": now,
            "turn_count": 0,
        }
        return session_id

    def session_exists(self, session_id: str) -> bool:
        """Check whether a session_id refers to an existing session.

        Parameters:
            session_id (str): The session_id to check.

        Returns:
            bool: True if the session exists, False otherwise.
        """
        return session_id in self._sessions

    def get_session(self, session_id: str) -> Dict[str, Any]:
        """Fetch a session's full state.

        Parameters:
            session_id (str): The session_id to look up.

        Returns:
            Dict[str, Any]: The session's state dict (session_id, messages,
            created_at, last_active, turn_count).

        Raises:
            SessionNotFoundError: If no session exists with this session_id.
        """
        if not self.session_exists(session_id):
            raise SessionNotFoundError(session_id)
        return self._sessions[session_id]

    def append_message(self, session_id: str, role: str, content: str) -> None:
        """Append a message to a session's history.

        Updates the session's last_active timestamp and increments its
        turn_count.

        Parameters:
            session_id (str): The session_id to append to.
            role (str): Message role, matching the Anthropic messages
                format (e.g. "user" or "assistant").
            content (str): The message content/text.

        Returns:
            None

        Raises:
            SessionNotFoundError: If no session exists with this session_id.
        """
        session = self.get_session(session_id)
        session["messages"].append({"role": role, "content": content})
        session["last_active"] = datetime.now()
        session["turn_count"] += 1

    def reset_session(self, session_id: str) -> None:
        """Clear a session's history and metadata back to empty.

        Parameters:
            session_id (str): The session_id to reset.

        Returns:
            None

        Raises:
            SessionNotFoundError: If no session exists with this session_id.
        """
        session = self.get_session(session_id)
        session["messages"] = []
        session["turn_count"] = 0
        session["last_active"] = datetime.now()


session_store = SessionStore()
