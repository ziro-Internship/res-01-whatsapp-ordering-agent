
"""HTTP API for the WhatsApp Ordering Agent."""

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_core.messages import HumanMessage, ToolMessage
from pydantic import BaseModel, Field

load_dotenv()

from app.graph import build_graph

app = FastAPI(title="Agent API")
graph = build_graph()


class ChatIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    message: str = Field(min_length=1, max_length=4000)


class ApproveIn(BaseModel):
    thread_id: str = Field(min_length=1, max_length=100)
    approve: bool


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

    if not body.approve:
        graph.update_state(
            config,
            {"pending_action": None, "approved": False},
        )
        return {
            "reply": "Okay, I won't do that.",
            "pending_action": None,
        }

    graph.update_state(
        config,
        {"approved": True},
        as_node="agent",
    )

    out = graph.invoke(None, config)

    # Return the actual tool result instead of the LLM's rewritten reply.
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
