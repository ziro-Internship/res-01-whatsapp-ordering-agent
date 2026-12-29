"""Demo payment-link creation tool."""

import json
import uuid
from decimal import Decimal, InvalidOperation
from pathlib import Path

import yaml
from langchain_core.tools import tool

CONFIG_FILE = Path(__file__).resolve().parents[2] / "config" / "client.yaml"


def _payment_config() -> dict:
    """Load payment settings from client.yaml."""

    if not CONFIG_FILE.exists():
        return {}

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    return config.get("payment", {})


@tool
def create_payment_link(amount: float) -> str:
    """Create a simulated payment link. Does not process real payments."""

    if isinstance(amount, bool):
        return "Payment amount must be a valid number."

    try:
        payment_amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        return "Payment amount must be a valid number."

    if not payment_amount.is_finite():
        return "Payment amount must be a finite number."

    if payment_amount <= 0:
        return "Payment amount must be greater than zero."

    config = _payment_config()

    if not config.get("enabled", False):
        return "Payment-link creation is currently disabled."

    if config.get("mode") != "demo":
        return "Only demo payment-link creation is supported."

    currency = str(config.get("currency", "INR")).upper()

    if currency != "INR":
        return "Unsupported currency. Only INR is supported."

    payment_id = f"DEMO-PAY-{uuid.uuid4().hex[:12].upper()}"

    return json.dumps(
        {
            "payment_id": payment_id,
            "amount": float(payment_amount),
            "currency": currency,
            "payment_url": (
                f"https://example.invalid/demo-payment/{payment_id}"
            ),
            "status": "pending",
            "mode": "demo",
            "message": "Demo payment link created. No real payment was processed.",
        },
        ensure_ascii=False,
    )