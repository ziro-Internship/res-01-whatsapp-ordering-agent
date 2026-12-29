import pytest

from app.tools.delivery_tool import check_delivery_zone


def test_serviceable_pincode(monkeypatch):
    monkeypatch.setattr(
        "app.tools.delivery_tool._delivery_config",
        lambda: {
            "enabled": True,
            "serviceable_pincodes": ["500001", "500002"],
        },
    )

    result = check_delivery_zone.invoke({"pincode": "500001"})

    assert '"delivery_available": true' in result


def test_non_serviceable_pincode(monkeypatch):
    monkeypatch.setattr(
        "app.tools.delivery_tool._delivery_config",
        lambda: {
            "enabled": True,
            "serviceable_pincodes": ["500001", "500002"],
        },
    )

    result = check_delivery_zone.invoke({"pincode": "500099"})

    assert '"delivery_available": false' in result


def test_invalid_pincode():
    result = check_delivery_zone.invoke({"pincode": "123"})

    assert "valid 6-digit" in result.lower()


def test_empty_pincode():
    result = check_delivery_zone.invoke({"pincode": " "})

    assert "provide" in result.lower()


def test_delivery_disabled(monkeypatch):
    monkeypatch.setattr(
        "app.tools.delivery_tool._delivery_config",
        lambda: {"enabled": False},
    )

    result = check_delivery_zone.invoke({"pincode": "500001"})

    assert "disabled" in result.lower()