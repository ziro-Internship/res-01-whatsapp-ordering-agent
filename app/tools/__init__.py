"""Tools available to the WhatsApp Restaurant Ordering Agent."""

from app.tools.example_tool import (
    calculate_order_total,
    check_item_availability,
    lookup_record,
    search_menu,
    send_message,
)

TOOLS = [
    lookup_record,
    search_menu,
    check_item_availability,
    calculate_order_total,
    send_message,
]

# Keep risky actions behind the human approval node.
NEEDS_APPROVAL = {"send_message"}