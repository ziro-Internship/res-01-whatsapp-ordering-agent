
"""Tools for the WhatsApp Restaurant Ordering Agent."""

import json
import re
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
        record
        for record in _records()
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

    # Normalize punctuation and spaces.
    cleaned_query = re.sub(r"[^a-z0-9\s-]", " ", q)
    cleaned_query = cleaned_query.replace("-", " ")
    cleaned_query = " ".join(cleaned_query.split())

    words = cleaned_query.split()

    # Full menu requests.
    full_menu_phrases = {
        "all",
        "show",
        "show me",
        "ok show me",
        "okay show me",
        "show me the restaurant menu",
        "show me the menu",
        "show restaurant menu",
        "display the menu",
        "display menu",
        "list the menu",
        "restaurant menu",
        "what is on the menu",
        "what s on the menu",
    }

    if cleaned_query in full_menu_phrases:
        selected_items = [
            item for item in menu_items
            if item.get("is_active", True)
        ]

        display_menu = [
            {
                "item_id": item["item_id"],
                "item_name": item["item_name"],
                "price": item["price"],
            }
            for item in selected_items
        ]

        return json.dumps(display_menu, ensure_ascii=False)

    # Available items requests.
    available_phrases = {
        "what items are available",
        "which items are available",
        "what food is available",
        "which food is available",
        "show available items",
        "list available items",
        "available items",
        "available food",
    }

    if cleaned_query in available_phrases:
        selected_items = [
            item for item in menu_items
            if item.get("is_active", True)
            and item.get("stock_count", 0) > 0
        ]

        display_menu = [
            {
                "item_id": item["item_id"],
                "item_name": item["item_name"],
                "price": item["price"],
            }
            for item in selected_items
        ]

        return json.dumps(display_menu, ensure_ascii=False)

    # Remove conversational words before searching.
    ignored_words = {
        "show", "me", "do", "you", "have", "are", "there",
        "any", "the", "available", "items", "item", "please",
        "what", "which", "is", "can", "i", "want", "to",
        "see", "list", "display", "give", "tell", "all",
        "ok", "okay", "food", "foods", "dishes", "dish",
        "menu", "full", "complete", "entire", "restaurant",
        "currently",
    }

    search_terms = [
        word for word in words
        if word not in ignored_words
    ]

    if not search_terms:
        return "Please provide a food name or category."

    normalized_query = " ".join(search_terms)

    # 1. Exact food-name match.
    exact_name_matches = [
        item for item in menu_items
        if item.get("item_name", "").lower() == normalized_query
        and item.get("is_active", True)
    ]

    if exact_name_matches:
        return json.dumps(exact_name_matches, ensure_ascii=False)

    # 2. Exact category or tag match.
    exact_category_or_tag_matches = []

    for item in menu_items:
        category = (
            item.get("category", "").lower().replace("-", " ")
        )

        tags = [
            str(tag).lower().replace("-", " ")
            for tag in item.get("tags", [])
        ]

        if (
            normalized_query == category
            or normalized_query in tags
        ) and item.get("is_active", True):
            exact_category_or_tag_matches.append(item)

    if exact_category_or_tag_matches:
        return json.dumps(
            exact_category_or_tag_matches,
            ensure_ascii=False,
        )

    # 3. Partial food-name, category, and tag matching.
    matches = []

    for item in menu_items:
        name = item.get("item_name", "").lower()
        category = item.get("category", "").lower()

        tags = [
            str(tag).lower().replace("-", " ")
            for tag in item.get("tags", [])
        ]

        searchable_text = " ".join([name, category] + tags)

        if (
            all(term in searchable_text for term in search_terms)
            and item.get("is_active", True)
        ):
            matches.append(item)

    if not matches:
        return "No matching menu items found."

    return json.dumps(matches, ensure_ascii=False)



@tool
def check_item_availability(item_name: str) -> str:
    """Check whether a menu item is active and currently in stock."""

    item = _find_menu_item(item_name)

    if not item:
        return f"Item not found: {item_name} was not found in the menu."

    if not item.get("is_active", True):
        return f"{item_name} is currently unavailable."

    stock = item.get("stock_count", 0)

    if stock <= 0:
        return f"{item_name} is out of stock."

    return f"{item_name} is available. Current stock: {stock}."


@tool
def calculate_order_total(item_name: str, quantity: int) -> str:
    """Calculate an order subtotal using the current menu price and stock."""

    if not item_name.strip():
        return "Please provide a menu item name."

    if quantity <= 0:
        return "Quantity must be greater than zero."

    item = _find_menu_item(item_name)

    if not item:
        return f"{item_name} was not found in the menu."

    if not item.get("is_active", True):
        return f"{item_name} is currently unavailable."

    stock = item.get("stock_count", 0)

    if quantity > stock:
        return f"Sorry, only {stock} units of {item_name} are available."

    unit_price = float(item["price"])
    subtotal = unit_price * quantity

    result = {
        "item_name": item["item_name"],
        "quantity": quantity,
        "unit_price": unit_price,
        "subtotal": round(subtotal, 2),
        "currency": _menu_data().get("currency", "INR"),
    }

    return json.dumps(result, ensure_ascii=False)


@tool
def send_message(to: str, text: str) -> str:
    """Simulate sending a message. This is a demo-only operation."""

    if not to.strip():
        return "Please provide a recipient."

    if not text.strip():
        return "Please provide message text."

    return f"(demo) message to {to}: {text}"
