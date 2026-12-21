
"""Picks the language model (Day 8).

With LLM_MODEL set, the real model is used.
Without it, OfflineLLM runs for local testing.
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
    """Rule-based stand-in for an LLM."""

    def bind_tools(self, _tools):
        return self

    def with_structured_output(self, schema):
        """Return structured responses for offline testing."""

        class OfflineStructuredOutput:
            def invoke(self, messages):
                last = messages[-1]
                text = last.content if isinstance(last, HumanMessage) else ""
                text = text if isinstance(text, str) else str(text)

                found = re.search(
                    r"(?:find|look ?up|search)\s+(.+)",
                    text,
                    re.I,
                )

                if found:
                    return schema(
                        intent="lookup_record",
                        message="I will look up the requested records.",
                        requires_approval=False,
                        tool_name="lookup_record",
                    )

                sent = re.search(
                    r"(?:send|message)\s+(\w+)\s*[:,-]\s*(.+)",
                    text,
                    re.I,
                )

                if sent:
                    return schema(
                        intent="send_message",
                        message="This message requires human approval.",
                        requires_approval=True,
                        tool_name="send_message",
                    )

                return schema(
                    intent="general_question",
                    message="I can help with restaurant-related questions.",
                    requires_approval=False,
                    tool_name=None,
                )

        return OfflineStructuredOutput()

    def invoke(self, messages: list[BaseMessage]) -> AIMessage:
        last = messages[-1]

        if isinstance(last, ToolMessage):
            return AIMessage(
                content=f"Here is what I found: {last.content}"
            )

        text = last.content if isinstance(last, HumanMessage) else ""
        text = text if isinstance(text, str) else str(text)

        found = re.search(
            r"(?:find|look ?up|search)\s+(.+)",
            text,
            re.I,
        )

        if found:
            return _call(
                "lookup_record",
                {"query": found.group(1).strip(" .?!")},
            )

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

        return AIMessage(
            content=(
                "I can look up records ('find <name or city>') "
                "or send a message ('send <name>: <text>')."
            )
        )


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
