"""The agent's state: everything the graph remembers (Days 9-11)."""

from typing import Annotated, Any, TypedDict

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class AgentState(TypedDict, total=False):
    # Chat history. add_messages appends new messages.
    messages: Annotated[list[BaseMessage], add_messages]

    # A risky action waiting for human approval.
    pending_action: dict[str, Any] | None

    # Set to True when a human approves the pending action.
    approved: bool

    # Structured response generated using AssistantResponse.
    assistant_response: dict[str, Any] | None