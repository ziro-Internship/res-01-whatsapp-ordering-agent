"""HTTP API for the WhatsApp Ordering Agent."""

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import BaseModel, Field, field_validator

load_dotenv()

from app.graph import build_graph

app = FastAPI(title="Agent API")
graph = build_graph()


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

    out = graph.invoke(
        {"messages": [HumanMessage(content=body.message)]},
        config,
    )

    return {
        "reply": out["messages"][-1].content,
        "pending_action": out.get("pending_action"),
    }


@app.post("/approve")
def approve(body: ApproveIn):
    config = {"configurable": {"thread_id": body.thread_id}}

    # Check that an action is actually waiting for approval.
    current_state = graph.get_state(config)
    pending_action = current_state.values.get("pending_action")

    if not pending_action:
        return {
            "reply": "No pending action to approve.",
            "pending_action": None,
        }

    # Reject the pending action.
    if not body.approve:
        graph.update_state(
            config,
            {"pending_action": None, "approved": False},
        )
        return {
            "reply": "Okay, I won't do that.",
            "pending_action": None,
        }

    # Approve and continue the graph.
    graph.update_state(
        config,
        {"approved": True},
        as_node="agent",
    )

    out = graph.invoke(None, config)

    # Return the actual tool result.
    tool_messages = [
        message
        for message in out["messages"]
        if isinstance(message, ToolMessage)
    ]

    reply = (
        tool_messages[-1].content
        if tool_messages
        else out["messages"][-1].content
    )

    return {
        "reply": reply,
        "pending_action": out.get("pending_action"),
    }