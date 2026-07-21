"""FastAPI application entrypoint.

Creates the FastAPI app instance, initializes the Anthropic client from
``app.config.settings``, and defines the health check endpoint. Chat
endpoints, session storage, and system prompt logic are added in a later
phase.
"""

from anthropic import Anthropic
from fastapi import FastAPI

from app.config import settings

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
