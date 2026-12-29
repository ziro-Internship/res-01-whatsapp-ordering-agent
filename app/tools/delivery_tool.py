"""Delivery-zone checking tool."""

import json
from pathlib import Path

import yaml
from langchain_core.tools import tool

CONFIG_FILE = Path(__file__).resolve().parents[2] / "config" / "client.yaml"


def _delivery_config() -> dict:
    """Load delivery configuration from client.yaml."""

    if not CONFIG_FILE.exists():
        return {}

    with CONFIG_FILE.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file) or {}

    return config.get("delivery", {})


@tool
def check_delivery_zone(pincode: str) -> str:
    """Check whether a customer's PIN code is in the configured delivery area."""

    pincode = pincode.strip()

    if not pincode:
        return "Please provide a delivery PIN code."

    if not pincode.isdigit() or len(pincode) != 6:
        return "Please provide a valid 6-digit Indian PIN code."

    config = _delivery_config()

    if not config.get("enabled", False):
        return "Delivery-zone checking is currently disabled."

    serviceable = config.get("serviceable_pincodes", [])

    if pincode in [str(code).strip() for code in serviceable]:
        return json.dumps(
            {
                "pincode": pincode,
                "delivery_available": True,
                "message": "Delivery is available in this PIN code.",
            }
        )

    return json.dumps(
        {
            "pincode": pincode,
            "delivery_available": False,
            "message": "Sorry, delivery is not available in this PIN code.",
        }
    )