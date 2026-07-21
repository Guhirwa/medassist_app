"""Application configuration.

Loads environment variables (via python-dotenv) and exposes them through
a single ``Settings`` object so the rest of the app never reads
``os.environ`` directly. Fails fast at import time with a clear error if
required secrets (e.g. ``ANTHROPIC_API_KEY``) are missing.
"""

import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    """Typed container for the app's configuration values.

    Reads configuration from environment variables on construction and
    validates that required values are present. Intended to be
    instantiated once, at import time, as the module-level ``settings``
    object below.

    Attributes:
        anthropic_api_key (str): API key for the Anthropic SDK client.
            Required; construction raises if it is missing or blank.
        model_name (str): Claude model identifier to use for completions.
            Defaults to "claude-haiku-4-5" if unset.
        max_tokens (int): Max tokens to request per completion. Defaults
            to 1024 if unset.

    Raises:
        RuntimeError: If ``ANTHROPIC_API_KEY`` is not set in the
            environment / ``.env`` file.
    """

    def __init__(self):
        anthropic_api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not anthropic_api_key:
            raise RuntimeError(
                "ANTHROPIC_API_KEY is not set. Copy .env.example to .env "
                "and fill in a valid Anthropic API key before starting "
                "the app."
            )
        self.anthropic_api_key = anthropic_api_key

        self.model_name = os.environ.get("MODEL_NAME", "claude-haiku-4-5")

        max_tokens_raw = os.environ.get("MAX_TOKENS", "5000")
        try:
            self.max_tokens = int(max_tokens_raw)
        except ValueError as exc:
            raise RuntimeError(
                f"MAX_TOKENS must be an integer, got: {max_tokens_raw!r}"
            ) from exc


settings = Settings()
