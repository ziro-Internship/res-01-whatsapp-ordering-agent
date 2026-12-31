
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

    def bind_tools(self, tools, **kwargs):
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
        normalized = text.lower().strip()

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

        # Detect complete menu questions.
        full_menu_phrases = (
            "show me the restaurant menu",
            "show me the menu",
            "display the menu",
            "display menu",
            "show restaurant menu",
            "what is on the menu",
            "what's on the menu",
            "list the menu",
            "restaurant menu",
            "show all food items",
            "show all items",
            "complete menu",
            "full menu",
        )

        available_items_phrases = (
            "what items are available",
            "which items are available",
            "what food is available",
            "which food is available",
            "show available items",
            "list available items",
            "available items",
            "available food",
        )

        if (
            normalized in full_menu_phrases
            or re.search(
                r"\b(show|display|list)\b.*\b(menu|dishes)\b",
                normalized,
            )
        ):
            return _call("search_menu", {"query": text})

        if (
            normalized in available_items_phrases
            or re.search(
                r"\b(what|which|show|list)\b.*"
                r"\b(items|food|dishes)\b.*\bavailable\b",
                normalized,
            )
        ):
            return _call("search_menu", {"query": text})

        # Detect explicit menu search requests.
        menu_search = re.search(
            r"\bsearch\s+menu\s+(.+)",
            text,
            re.I,
        )

        if menu_search:
            query = menu_search.group(1).strip(" .?!")
            return _call("search_menu", {"query": query})

        # Detect requests written as "menu Rice".
        menu_query = re.search(
            r"^\s*menu\s+(.+?)\s*$",
            text,
            re.I,
        )

        if menu_query:
            query = menu_query.group(1).strip(" .?!")
            return _call("search_menu", {"query": query})

        # Detect specific food and food price questions.
        # This must come BEFORE availability detection.
        food_search = re.search(
            r"^\s*(?:show me|show|tell me about|"
            r"what is the price of|what's the price of|"
            r"what is|what's|how much is|price of)\s+"
            r"(.+?)\s*[?.!]*$",
            text,
            re.I,
        )

        if food_search:
            query = food_search.group(1).strip(" .?!")

            return _call(
                "search_menu",
                {"query": query},
            )

        # Detect item availability requests.
        availability = re.search(
            r"(?:check availability of|check availability for|"
            r"is)\s+(.+?)(?:\s+available)?[?.!]*$",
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
            word in normalized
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

    normalized = text.lower().strip()

    if re.search(r"\b(send|message)\b", text, re.I):
        tool_name = "send_message"
        requires_approval = True

    elif re.search(r"\b(find|look up)\b", text, re.I):
        tool_name = "lookup_record"
        requires_approval = False

    elif (
        "menu" in normalized
        or "available items" in normalized
        or "items are available" in normalized
        or re.search(
            r"\b(show me|show|tell me about|price of|how much is)\b",
            normalized,
        )
    ):
        tool_name = "search_menu"
        requires_approval = False

    elif re.search(
        r"\b(check availability|available|stock)\b",
        text,
        re.I,
    ):
        tool_name = "check_item_availability"
        requires_approval = False

    elif re.search(
        r"\b(calculate|subtotal|total)\b",
        text,
        re.I,
    ):
        tool_name = "calculate_order_total"
        requires_approval = False

    elif re.search(r"\b(hello|hi|hey)\b", text, re.I):
        return {
            "intent": "greeting",
            "message": "Hello! How can I help with your restaurant order?",
            "requires_approval": False,
            "tool_name": None,
        }

    else:
        return {
            "intent": "general_question",
            "message": "I can help with restaurant-related questions.",
            "requires_approval": False,
            "tool_name": None,
        }

    return {
        "intent": tool_name,
        "message": f"Request identified: {tool_name}.",
        "requires_approval": requires_approval,
        "tool_name": tool_name,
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
