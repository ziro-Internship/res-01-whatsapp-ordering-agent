"""Optional Langfuse tracing configuration."""

import os

from langfuse import get_client
from langfuse.langchain import CallbackHandler


def get_langfuse_handler():
    """Return a Langfuse callback when credentials are configured."""

    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "").strip()

    if not public_key or not secret_key:
        return None

    # Initialize the Langfuse client using environment variables.
    client = get_client()

    # Create the LangChain callback handler.
    return CallbackHandler()