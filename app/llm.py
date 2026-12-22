
"""Picks the language model (Day 8).

With LLM_MODEL set, a configured LangChain chat model is used.
Without it, OfflineLLM provides local testing without an API key.
"""

import os
import re
import uuid

from langchain_core.messages import (
    AIMessage,
    BaseMessage,
    HumanMessage,
    ToolMessage,
)


class OfflineLLM:
    """Rule-based stand-in for an LLM during local testing."""

    def bind_tools(self, tools):
        self.tools = tools
        return self

    def with_structured_output(self, schema):
        """Return structured responses for offline testing."""

        class OfflineStructuredOutput:
            def invoke(self, messages):
                text = _last_human_text(messages)
                return schema(**_structured_response(text))

        return OfflineStructuredOutput()

    def invoke(self, messages: list[BaseMessage]) -> AIMessage:
        last = messages[-1]

        if isinstance(last, ToolMessage):
            return AIMessage(
                content=f"Here is what I found: {last.content}"
            )

        text = _last_human_text(messages)

        # Detect demo message requests.
        sent = re.search(
            r"(?:send|message)\s+(\w+)\s*[:,-]\s*(.+)",
            text,
            re.I,
        )

        if sent:
            return _call(
                "send_message",
                {
                    "to": sent.group(1),
                    "text": sent.group(2).strip(),
                },
            )

        # Detect customer record lookup requests.
        if re.search(r"\b(find|look up)\b", text, re.I):
            query = re.sub(
                r".*?\b(?:find|look up)\b\s*",
                "",
                text,
                flags=re.I,
            ).strip(" .?!")

            return _call("lookup_record", {"query": query})

        # Detect menu search requests.
        menu_search = re.search(
            r"\b(?:search\s+menu|search|menu)\s+(.+)",
            text,
            re.I,
        )

        if menu_search:
            query = menu_search.group(1).strip(" .?!")
            return _call("search_menu", {"query": query})

        # Detect item availability requests.
        availability = re.search(
            r"(?:check availability of|check availability for|is)\s+(.+?)(?:\s+available)?[?.!]*$",
            text,
            re.I,
        )

        if availability:
            return _call(
                "check_item_availability",
                {
                    "item_name": availability.group(1).strip(" .?!")
                },
            )

        # Detect subtotal calculation requests.
        quantity = re.search(
            r"(\d+)\s+(.+)",
            text,
        )

        if quantity and any(
            word in text.lower()
            for word in ("calculate", "total", "subtotal")
        ):
            return _call(
                "calculate_order_total",
                {
                    "item_name": quantity.group(2).strip(" .?!"),
                    "quantity": int(quantity.group(1)),
                },
            )

        return AIMessage(
            content=(
                "I can help search the restaurant menu, "
                "check item availability, and calculate subtotals."
            )
        )


def _last_human_text(messages) -> str:
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            content = message.content
            return content if isinstance(content, str) else str(content)

    return ""


def _structured_response(text: str) -> dict:
    """Build a structured response for the offline testing model."""

    patterns = [
        (r"\b(send|message)\b", "send_message", True),
        (r"\b(find|look up)\b", "lookup_record", False),
        (r"\b(search|menu)\b", "search_menu", False),
        (
            r"\b(check availability|available|stock)\b",
            "check_item_availability",
            False,
        ),
        (
            r"\b(calculate|subtotal|total)\b",
            "calculate_order_total",
            False,
        ),
    ]

    for pattern, tool_name, requires_approval in patterns:
        if re.search(pattern, text, re.I):
            return {
                "intent": tool_name,
                "message": f"Request identified: {tool_name}.",
                "requires_approval": requires_approval,
                "tool_name": tool_name,
            }

    if re.search(r"\b(hello|hi|hey)\b", text, re.I):
        return {
            "intent": "greeting",
            "message": "Hello! How can I help with your restaurant order?",
            "requires_approval": False,
            "tool_name": None,
        }

    return {
        "intent": "general_question",
        "message": "I can help with restaurant-related questions.",
        "requires_approval": False,
        "tool_name": None,
    }


def _call(name: str, args: dict) -> AIMessage:
    return AIMessage(
        content="",
        tool_calls=[
            {
                "name": name,
                "args": args,
                "id": f"call_{uuid.uuid4().hex[:8]}",
            }
        ],
    )


def get_llm():
    model = os.getenv("LLM_MODEL", "").strip()

    if not model:
        return OfflineLLM()

    from langchain.chat_models import init_chat_model

    return init_chat_model(model, temperature=0)
