
"""LangGraph workflow for the WhatsApp Restaurant Ordering Agent."""

import json
import re
from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.llm import get_llm
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS


SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def format_menu_response(user_text: str, tool_result: str) -> str:
    """Create a natural response from menu tool results."""

    try:
        items = json.loads(tool_result)
    except (json.JSONDecodeError, TypeError):
        return f"Here is what I found: {tool_result}"

    if not isinstance(items, list):
        return f"Here is what I found: {tool_result}"

    if not items:
        return "Sorry, I couldn't find any matching food items."

    question = user_text.lower()

    if "spicy" in question:
        introduction = (
            "Yes! We have some delicious spicy options at Tasty Bites:"
        )
        follow_up = "Would you like to try any of these?"

    elif "vegetarian" in question or "veg food" in question:
        introduction = "Sure! Here are our vegetarian options:"
        follow_up = "Would you like to order any of these?"

    elif "side dish" in question or "side dishes" in question:
        introduction = "Sure! Here are our available side dishes:"
        follow_up = "Would you like to add a side dish to your order?"

    elif "price" in question or "how much" in question:
        if len(items) == 1:
            item = items[0]
            return (
                f"{item.get('item_name', 'This item')} costs "
                f"₹{item.get('price', 'price unavailable')}. "
                "Would you like to order it?"
            )
        introduction = "Here are the matching food items and their prices:"
        follow_up = "Would you like to order one?"

    elif len(items) == 1:
        item = items[0]
        return (
            f"Sure! We have {item.get('item_name', 'this item')} "
            f"for ₹{item.get('price', 'price unavailable')}. "
            "Would you like to order it?"
        )

    elif "available" in question:
        introduction = "Here are the items currently available:"
        follow_up = "Would you like to order anything?"

    elif "menu" in question:
        introduction = "Here is our restaurant menu:"
        follow_up = "Would you like to know more about any item?"

    else:
        introduction = "Sure! Here are the matching food options:"
        follow_up = "Would you like to try any of these?"

    lines = [introduction]

    for item in items:
        name = item.get("item_name", "Unknown item")
        price = item.get("price", "Price unavailable")
        lines.append(f"- {name} — ₹{price}")

    lines.append(follow_up)

    return "\n".join(lines)


def build_graph(llm=None, checkpointer=None):
    """Build and compile the restaurant ordering agent graph."""

    base_model = llm or get_llm()

    try:
        model = base_model.bind_tools(
            TOOLS,
            tool_choice="auto",
        )
    except TypeError:
        model = base_model.bind_tools(TOOLS)

    if hasattr(model, "with_retry"):
        model = model.with_retry(
            stop_after_attempt=3,
            wait_exponential_jitter=True,
        )

    def agent(state: AgentState):
        messages = state["messages"]
        last_message = messages[-1]

        conversation = [
            SystemMessage(content=SYSTEM_PROMPT),
            *messages,
        ]

        # Process tool results.
        if isinstance(last_message, ToolMessage):
            previous_response = dict(
                state.get("assistant_response") or {}
            )

            user_text = ""
            for message in reversed(messages):
                if getattr(message, "type", "") == "human":
                    user_text = str(message.content)
                    break

            if last_message.name == "search_menu":
                response_text = format_menu_response(
                    user_text,
                    last_message.content,
                )

                reply = AIMessage(content=response_text)

            else:
                reply = model.invoke(conversation)
                response_text = reply.content or ""

            previous_response.update({
                "message": response_text,
                "requires_approval": False,
            })

            if isinstance(reply, AIMessage) and reply.tool_calls:
                tool_name = reply.tool_calls[0]["name"]

                previous_response.update({
                    "intent": tool_name,
                    "tool_name": tool_name,
                    "requires_approval": (
                        tool_name in NEEDS_APPROVAL
                    ),
                })

            return {
                "messages": [reply],
                "assistant_response": previous_response,
            }

        # Understand the latest customer message.
        reply = model.invoke(conversation)

        if isinstance(reply, AIMessage) and reply.tool_calls:
            tool_name = reply.tool_calls[0]["name"]

            assistant_response = {
                "intent": tool_name,
                "message": f"Processing your request using {tool_name}.",
                "requires_approval": (
                    tool_name in NEEDS_APPROVAL
                ),
                "tool_name": tool_name,
            }

            return {
                "messages": [reply],
                "assistant_response": assistant_response,
            }

        response_text = reply.content or ""
        user_text = str(last_message.content).strip()

        is_greeting = bool(
            re.search(
                r"\b(hello|hi|hey|good morning|good afternoon|good evening)\b",
                user_text,
                re.IGNORECASE,
            )
        )

        assistant_response = {
            "intent": (
                "greeting" if is_greeting else "general_question"
            ),
            "message": response_text,
            "requires_approval": False,
            "tool_name": None,
        }

        return {
            "messages": [reply],
            "assistant_response": assistant_response,
        }

    def after_agent(state: AgentState):
        last = state["messages"][-1]

        if isinstance(last, AIMessage) and last.tool_calls:
            return "approval"

        return END

    def approval(state: AgentState):
        calls = state["messages"][-1].tool_calls

        risky = [
            call for call in calls
            if call["name"] in NEEDS_APPROVAL
        ]

        if risky and not state.get("approved"):
            return {"pending_action": risky[0]}

        return {
            "pending_action": None,
            "approved": False,
        }

    def after_approval(state: AgentState):
        if state.get("pending_action"):
            return END

        return "tools"

    graph = StateGraph(AgentState)

    graph.add_node("agent", agent)
    graph.add_node("approval", approval)
    graph.add_node("tools", ToolNode(TOOLS))

    graph.add_edge(START, "agent")

    graph.add_conditional_edges(
        "agent",
        after_agent,
        ["approval", END],
    )

    graph.add_conditional_edges(
        "approval",
        after_approval,
        ["tools", END],
    )

    graph.add_edge("tools", "agent")

    return graph.compile(
        checkpointer=checkpointer or MemorySaver()
    )


if __name__ == "__main__":
    from dotenv import load_dotenv
    from langchain_core.messages import HumanMessage

    load_dotenv()

    graph = build_graph()
    config = {"configurable": {"thread_id": "cli"}}

    print("Type a message (Ctrl+C to stop).")

    while True:
        out = graph.invoke(
            {"messages": [HumanMessage(content=input("> "))]},
            config,
        )

        if out.get("pending_action"):
            print("Needs your approval:", out["pending_action"])

            if input("Approve? (y/n): ").strip().lower() == "y":
                graph.update_state(
                    config,
                    {"approved": True},
                    as_node="agent",
                )
                out = graph.invoke(None, config)
            else:
                graph.update_state(
                    config,
                    {
                        "pending_action": None,
                        "approved": False,
                    },
                )
                print("Okay, cancelled.")
                continue

        print("Structured response:", out.get("assistant_response"))
        print(out["messages"][-1].content)
