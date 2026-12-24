"""Tools for the WhatsApp Restaurant Ordering Agent."""

import json
from pathlib import Path

from langchain_core.tools import tool

DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "sample.json"
MENU_FILE = Path(__file__).resolve().parents[2] / "data" / "menu.json"


def _records() -> list[dict]:
    if not DATA_FILE.exists():
        return []
    return json.loads(DATA_FILE.read_text(encoding="utf-8"))


def _menu_data() -> dict:
    if not MENU_FILE.exists():
        return {"menu": []}
    return json.loads(MENU_FILE.read_text(encoding="utf-8"))


def _find_menu_item(item_name: str) -> dict | None:
    query = item_name.strip().lower()

    if not query:
        return None

    for item in _menu_data().get("menu", []):
        if item.get("item_name", "").lower() == query:
            return item

    return None


@tool
def lookup_record(query: str) -> str:
    """Find synthetic customer records by name or city. Returns at most 5 matches."""
    q = query.strip().lower()

    if not q:
        return "[]"

    hits = [
        r for r in _records()
        if q in r.get("name", "").lower()
        or q in r.get("city", "").lower()
    ]

    return json.dumps(hits[:5], ensure_ascii=False)


@tool
def search_menu(query: str) -> str:
    """Search restaurant menu items by food name or category and return their prices."""
    q = query.strip().lower()

    if not q:
        return "Please provide a food name or category."

    matches = [
        item for item in _menu_data().get("menu", [])
        if q in item.get("item_name", "").lower()
        or q in item.get("category", "").lower()
    ]

    if not matches:
        return "No matching menu items found."

    return json.dumps(matches, ensure_ascii=False)


@tool
def check_item_availability(item_name: str) -> str:
    """Check whether an exact menu item is active and has stock available."""
    if not item_name.strip():
        return "Please provide a menu item name."

    item = _find_menu_item(item_name)

    if item is None:
        return "Item not found in the menu."

    if not item.get("is_active", False):
        return f"{item['item_name']} is not currently on the active menu."

    stock = item.get("stock_count", 0)

    if stock <= 0:
        return f"{item['item_name']} is currently out of stock."

    return f"{item['item_name']} is available. Stock: {stock}."


@tool
def calculate_order_total(item_name: str, quantity: int) -> str:
    """Calculate the subtotal for one menu item using its stored price."""

    if not item_name.strip():
        return "Please provide a menu item name."

    if isinstance(quantity, bool) or not isinstance(quantity, int):
        return "Quantity must be a whole number."

    if quantity <= 0:
        return "Quantity must be greater than zero."

    item = _find_menu_item(item_name)

    if item is None:
        return "Item not found in the menu."

    if not item.get("is_active", False):
        return "This item is not currently active."

    stock = item.get("stock_count", 0)

    if quantity > stock:
        return (
            f"Only {stock} units of {item['item_name']} are available. "
            "Please reduce the quantity."
        )

    # Python performs the calculation, not the LLM.
    total = item["price"] * quantity

    return json.dumps(
        {
            "item_name": item["item_name"],
            "quantity": quantity,
            "unit_price": item["price"],
            "subtotal": round(total, 2),
            "currency": "INR",
        },
        ensure_ascii=False,
    )


@tool
def send_message(to: str, text: str) -> str:
    """Demo message action. Requires human approval before execution."""

    to = to.strip()
    text = text.strip()

    if not to:
        return "Recipient name cannot be empty."

    if not text:
        return "Message text cannot be empty."

    return f"(demo) message to {to}: {text}"