import json

import pytest
from pydantic import ValidationError

from app.tools.example_tool import (
    calculate_order_total,
    check_item_availability,
    lookup_record,
    search_menu,
    send_message,
)


def test_lookup_finds_by_city():
    hits = json.loads(lookup_record.invoke({"query": "Hyderabad"}))

    assert hits, "expected at least one record in Hyderabad"
    assert all(h["city"] == "Hyderabad" for h in hits)
    assert len(hits) <= 5


def test_lookup_empty_query_returns_nothing():
    assert lookup_record.invoke({"query": "  "}) == "[]"


def test_send_message_is_demo_only():
    result = send_message.invoke({"to": "Ravi", "text": "hello"})
    assert "(demo)" in result


def test_search_menu_finds_chicken_biryani():
    result = json.loads(search_menu.invoke({"query": "Chicken Biryani"}))

    assert len(result) == 1
    assert result[0]["item_name"] == "Chicken Biryani"
    assert result[0]["price"] == 160.00


def test_search_menu_finds_biryani_category():
    result = json.loads(search_menu.invoke({"query": "Biryani"}))

    assert len(result) == 2


def test_search_menu_empty_query():
    result = search_menu.invoke({"query": " "})

    assert "provide" in result.lower()


def test_check_available_item():
    result = check_item_availability.invoke(
        {"item_name": "Chicken Biryani"}
    )

    assert "available" in result.lower()


def test_check_out_of_stock_item():
    result = check_item_availability.invoke(
        {"item_name": "Paneer Fried Rice"}
    )

    assert "out of stock" in result.lower()


def test_check_unknown_item():
    result = check_item_availability.invoke(
        {"item_name": "Unknown Pizza"}
    )

    assert "not found" in result.lower()


def test_calculate_order_subtotal():
    result = json.loads(
        calculate_order_total.invoke(
            {"item_name": "Chicken Biryani", "quantity": 2}
        )
    )

    assert result["quantity"] == 2
    assert result["unit_price"] == 160.00
    assert result["subtotal"] == 320.00


def test_calculate_order_rejects_zero_quantity():
    result = calculate_order_total.invoke(
        {"item_name": "Chicken Biryani", "quantity": 0}
    )

    assert "greater than zero" in result.lower()


def test_calculate_order_rejects_quantity_above_stock():
    result = calculate_order_total.invoke(
        {"item_name": "Chicken Biryani", "quantity": 25}
    )

    assert "only 20 units" in result.lower()


def test_send_message_rejects_empty_recipient():
    result = send_message.invoke({"to": "  ", "text": "Hello"})

    assert "recipient" in result.lower()


def test_send_message_rejects_empty_text():
    result = send_message.invoke({"to": "Ravi", "text": "  "})

    assert "message text" in result.lower()


def test_calculate_order_rejects_empty_item_name():
    result = calculate_order_total.invoke(
        {"item_name": "  ", "quantity": 2}
    )

    assert "menu item name" in result.lower()


def test_calculate_order_rejects_decimal_quantity():
    with pytest.raises(ValidationError):
        calculate_order_total.invoke(
            {"item_name": "Chicken Biryani", "quantity": 2.5}
        )
def test_search_menu_returns_all_items():
    result = json.loads(search_menu.invoke({"query": "all"}))

    assert len(result) == 7


def test_search_menu_finds_side_dishes():
    result = json.loads(search_menu.invoke({"query": "Side Dish"}))

    assert len(result) == 4


def test_search_menu_finds_spicy_item():
    result = json.loads(search_menu.invoke({"query": "Mirchi Ka Salan"}))

    assert len(result) == 1
    assert result[0]["item_name"] == "Mirchi Ka Salan"