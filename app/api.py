
"""HTTP API for the WhatsApp Ordering Agent."""

from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import BaseModel, Field, field_validator

load_dotenv()

from app.graph import build_graph
from app.tracing import get_langfuse_handler

app = FastAPI(title="WhatsApp Restaurant Ordering Agent API")

# Initialize the agent graph
graph = build_graph()


def get_reply(messages):
    """Get the latest non-empty assistant response."""
    for message in reversed(messages):
        if isinstance(message, AIMessage) and message.content:
            return message.content

    for message in reversed(messages):
        if isinstance(message, ToolMessage) and message.content:
            return message.content

    return "No response received."


def get_invoke_config(config):
    """Add Langfuse tracing when credentials are configured."""
    handler = get_langfuse_handler()

    return {
        **config,
        "callbacks": [handler] if handler else [],
    }


# Serve the Web Chat homepage
@app.get("/")
def home():
    html_file = Path(__file__).parent / "static" / "index.html"
    return FileResponse(html_file)


class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)

    @field_validator("thread_id", "message")
    @classmethod
    def reject_blank_input(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Input cannot be empty or contain only spaces.")
        return value.strip()


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool

    @field_validator("thread_id")
    @classmethod
    def reject_blank_thread_id(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Thread ID cannot be empty.")
        return value.strip()


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat")
def chat(body: ChatIn):
    config = {"configurable": {"thread_id": body.thread_id}}
    invoke_config = get_invoke_config(config)

    out = graph.invoke(
        {"messages": [HumanMessage(content=body.message)]},
        invoke_config,
    )

    pending_action = out.get("pending_action")

    if pending_action:
        reply = (
            "This action needs your approval. "
            "Please choose Approve or Reject."
        )
    else:
        reply = get_reply(out["messages"])

    return {
        "reply": reply,
        "pending_action": pending_action,
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    # Check for a pending action
    current_state = graph.get_state(config)
    pending_action = current_state.values.get("pending_action")

    if not pending_action:
        return {
            "reply": "No pending action to approve.",
            "pending_action": None,
        }

    # Reject the pending action
    if not body.approve:
        graph.update_state(
            config,
            {
                "pending_action": None,
                "approved": False,
            },
        )

        return {
            "reply": "Okay, I won't do that.",
            "pending_action": None,
        }

    # Approve and continue the graph with Langfuse tracing
    graph.update_state(
        config,
        {"approved": True},
        as_node="agent",
    )

    invoke_config = get_invoke_config(config)
    out = graph.invoke(None, invoke_config)

    # Return the actual tool result after approval
    tool_messages = [
        message
        for message in out["messages"]
        if isinstance(message, ToolMessage)
    ]

    reply = (
        tool_messages[-1].content
        if tool_messages
        else get_reply(out["messages"])
    )

    return {
        "reply": reply,
        "pending_action": out.get("pending_action"),
    }
