
"""HTTP API for the WhatsApp Ordering Agent."""

import json
from pathlib import Path

import edge_tts
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, Response
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from pydantic import BaseModel, Field, field_validator

load_dotenv()

from app.graph import build_graph
from app.tracing import get_langfuse_handler

app = FastAPI(title="WhatsApp Restaurant Ordering Agent API")

# Initialize the agent graph
graph = build_graph()

# Fixed Telugu male voice
TELUGU_MALE_VOICE = "te-IN-MohanNeural"


def format_menu_reply(reply: str) -> str:
    """Convert JSON menus and Markdown tables into readable lists."""

    if not isinstance(reply, str):
        return str(reply)

    # 1. Handle Markdown menu tables.
    table_items = []

    for line in reply.splitlines():
        stripped = line.strip()

        if "|" not in stripped:
            continue

        cells = [
            cell.strip()
            for cell in stripped.strip("|").split("|")
        ]

        # Skip Markdown table separator rows.
        if cells and all(
            cell and all(char in "-: " for char in cell)
            for cell in cells
        ):
            continue

        # Skip table headings.
        if len(cells) >= 3:
            heading = " ".join(cells).lower()
            if "food item" in heading or (
                "item" in heading and "price" in heading
            ):
                continue

        # Menu rows have a number, item name and price.
        if len(cells) >= 3 and cells[0].isdigit():
            table_items.append((cells[1], cells[2]))

    if table_items:
        lines = ["Here is our restaurant menu:"]

        for name, price in table_items:
            lines.append(f"- {name} — {price}")

        return "\n".join(lines)

    # 2. Handle JSON menu responses.
    try:
        items = json.loads(reply)

    except (json.JSONDecodeError, TypeError):
        # Also handle text containing an embedded JSON array.
        start = reply.find("[")

        if start == -1:
            return reply

        try:
            items, _ = json.JSONDecoder().raw_decode(
                reply[start:]
            )
        except json.JSONDecodeError:
            return reply

    if not isinstance(items, list) or not items:
        return reply

    lines = ["Here are the menu items:"]

    for item in items:
        if not isinstance(item, dict):
            return reply

        name = item.get("item_name")
        price = item.get("price")

        if name is None or price is None:
            return reply

        lines.append(f"- {name} — ₹{price}")

    return "\n".join(lines)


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
            raise ValueError(
                "Input cannot be empty or contain only spaces."
            )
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


class TTSIn(BaseModel):
    text: str = Field(min_length=1, max_length=4000)

    @field_validator("text")
    @classmethod
    def reject_blank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text cannot be empty.")
        return value.strip()


@app.get("/health")
def health():
    return {"ok": True}


# Generate Telugu speech using the male voice
@app.post("/tts")
async def text_to_speech(body: TTSIn):
    audio_data = bytearray()

    try:
        communicate = edge_tts.Communicate(
            text=body.text,
            voice=TELUGU_MALE_VOICE,
        )

        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_data.extend(chunk["data"])

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=(
                "Telugu voice generation failed. "
                "Check your internet connection and try again."
            ),
        ) from exc

    if not audio_data:
        raise HTTPException(
            status_code=502,
            detail="No audio was generated.",
        )

    return Response(
        content=bytes(audio_data),
        media_type="audio/mpeg",
    )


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
        reply = format_menu_reply(reply)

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

    reply = format_menu_reply(reply)

    return {
        "reply": reply,
        "pending_action": out.get("pending_action"),
    }
