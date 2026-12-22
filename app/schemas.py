
from typing import Literal

from pydantic import BaseModel, Field


class AssistantResponse(BaseModel):
    """Structured response format for the restaurant ordering assistant."""

    intent: Literal[
        "greeting",
        "lookup_record",
        "search_menu",
        "check_item_availability",
        "calculate_order_total",
        "send_message",
        "general_question",
    ] = Field(description="The user's main intent")

    message: str = Field(description="The assistant's reply")

    requires_approval: bool = Field(
        description="Whether the requested action needs human approval"
    )

    tool_name: str | None = Field(
        default=None,
        description="The tool selected, if any",
    )
