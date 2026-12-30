"""LangGraph workflow for the WhatsApp Restaurant Ordering Agent."""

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


def build_graph(llm=None, checkpointer=None):
    """Build and compile the restaurant ordering agent graph."""

    base_model = llm or get_llm()

    # Allow the model to call tools when needed.
    # It can also answer normally without calling a tool.
    try:
        model = base_model.bind_tools(
            TOOLS,
            tool_choice="auto",
        )
    except TypeError:
        # Compatibility with OfflineLLM used in local tests.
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

        # After a tool executes, let the model explain the result.
        if isinstance(last_message, ToolMessage):
            reply = model.invoke(conversation)

            previous_response = dict(
                state.get("assistant_response") or {}
            )

            previous_response.update({
                "message": reply.content or "",
                "requires_approval": False,
            })

            # Handle another tool call if the model requests one.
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

        # Ask the model to understand the latest customer message.
        reply = model.invoke(conversation)

        # If a tool is needed, execute the tool workflow.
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

        # No tool is needed.
        response_text = reply.content or ""
        user_text = str(last_message.content).strip()

        # Identify simple English greetings.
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
