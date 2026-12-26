
"""LangGraph workflow for the WhatsApp Restaurant Ordering Agent."""

from pathlib import Path

from langchain_core.messages import AIMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode

from app.llm import get_llm
from app.schemas import AssistantResponse
from app.state import AgentState
from app.tools import NEEDS_APPROVAL, TOOLS


SYSTEM_PROMPT = (
    Path(__file__).parent / "prompts" / "system.md"
).read_text(encoding="utf-8")


def build_graph(llm=None, checkpointer=None):
    """Build and compile the restaurant ordering agent graph."""

    base_model = llm or get_llm()

    # Configure tools before adding retry handling.
    model = base_model.bind_tools(TOOLS)

    structured_model = base_model.with_structured_output(
        AssistantResponse
    )

    # Apply retries only when the model supports retry handling.
    if hasattr(model, "with_retry"):
        model = model.with_retry(
            stop_after_attempt=3,
            wait_exponential_jitter=True,
        )

    if hasattr(structured_model, "with_retry"):
        structured_model = structured_model.with_retry(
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

        # After a tool executes, summarize its result.
        if isinstance(last_message, ToolMessage):
            reply = model.invoke(conversation)

            previous_response = dict(
                state.get("assistant_response") or {}
            )

            previous_response.update({
                "message": reply.content or "",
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

        # First, check whether a tool is required.
        reply = model.invoke(conversation)

        if isinstance(reply, AIMessage) and reply.tool_calls:
            tool_name = reply.tool_calls[0]["name"]

            assistant_response = {
                "intent": tool_name,
                "message": f"Processing your request using {tool_name}.",
                "requires_approval": tool_name in NEEDS_APPROVAL,
                "tool_name": tool_name,
            }

            return {
                "messages": [reply],
                "assistant_response": assistant_response,
            }

        # No tool is required. Generate the structured response.
        structured = structured_model.invoke(conversation)

        final_reply = AIMessage(content=structured.message)

        return {
            "messages": [final_reply],
            "assistant_response": structured.model_dump(),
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
