"""Tools available to the WhatsApp Restaurant Ordering Agent."""

from app.tools.example_tool import (
    calculate_order_total,
    check_item_availability,
    lookup_record,
    search_menu,
    send_message,
)

from app.tools.retrieval_tool import search_restaurant_knowledge
from app.tools.delivery_tool import check_delivery_zone
from app.tools.payment_tool import create_payment_link


TOOLS = [
    lookup_record,
    search_menu,
    check_item_availability,
    calculate_order_total,
    check_delivery_zone,
    create_payment_link,
    send_message,
    search_restaurant_knowledge,
]

# Keep risky actions behind the human approval node.
NEEDS_APPROVAL = {"send_message"}