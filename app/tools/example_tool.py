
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
        record for record in _records()
        if q in record.get("name", "").lower()
        or q in record.get("city", "").lower()
    ]

    return json.dumps(hits[:5], ensure_ascii=False)


@tool
def search_menu(query: str) -> str:
    """Search menu items by food name, category, tags, or return the complete menu."""

    q = query.strip().lower()

    if not q:
        return "Please provide a food name or category."

    menu_items = _menu_data().get("menu", [])

    # Return the complete menu with customer-facing fields only.
    all_menu_queries = {
        "all",
        "all items",
        "all menu items",
        "menu",
        "full menu",
        "complete menu",
        "show menu",
        "entire menu",
    }

    if q in all_menu_queries:
        display_menu = [
            {
                "item_id": item["item_id"],
                "item_name": item["item_name"],
                "price": item["price"]
            }
            for item in menu_items
        ]

        return json.dumps(display_menu, ensure_ascii=False)

    # Normalize natural-language queries.
    ignored_words = {
        "show", "me", "do", "you", "have", "are", "there",
        "any", "the", "available", "items", "item", "please",
    }

    search_terms = [
        word
        for word in q.replace("-", " ").split()
        if word not in ignored_words
    ]

    normalized_query = " ".join(search_terms)

    if not normalized_query:
        return "Please provide a food name or category."

    # 1. Exact food-name match has the highest priority.
    exact_name_matches = [
        item
        for item in menu_items
        if item.get("item_name", "").lower() == normalized_query
    ]

    if exact_name_matches:
        return json.dumps(exact_name_matches, ensure_ascii=False)

    # 2. Exact category or tag match.
    exact_category_or_tag_matches = []

    for item in menu_items:
        category = (
            item.get("category", "")
            .lower()
            .replace("-", " ")
        )

        tags = [
            str(tag).lower().replace("-", " ")
            for tag in item.get("tags", [])
        ]

        if normalized_query == category or normalized_query in tags:
            exact_category_or_tag_matches.append(item)

    if exact_category_or_tag_matches:
        return json.dumps(
            exact_category_or_tag_matches,
            ensure_ascii=False,
        )

    # 3. Partial matching: all search terms must match.
    matches = []

    for item in menu_items:
        name = item.get("item_name", "").lower()
        category = item.get("category", "").lower()

        tags = [
            str(tag).lower().replace("-", " ")
            for tag in item.get("tags", [])
        ]

        searchable_text = " ".join([name, category] + tags)

        if all(term in searchable_text for term in search_terms):
            matches.append(item)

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
