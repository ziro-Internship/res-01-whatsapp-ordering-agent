import json

from app.tools.payment_tool import create_payment_link


def test_create_demo_payment_link(monkeypatch):
    monkeypatch.setattr(
        "app.tools.payment_tool._payment_config",
        lambda: {
            "enabled": True,
            "mode": "demo",
            "currency": "INR",
        },
    )

    result = create_payment_link.invoke({"amount": 500})
    data = json.loads(result)

    assert data["amount"] == 500.0
    assert data["currency"] == "INR"
    assert data["status"] == "pending"
    assert data["mode"] == "demo"
    assert ".invalid" in data["payment_url"]


def test_create_fractional_payment_link(monkeypatch):
    monkeypatch.setattr(
        "app.tools.payment_tool._payment_config",
        lambda: {
            "enabled": True,
            "mode": "demo",
            "currency": "INR",
        },
    )

    result = create_payment_link.invoke({"amount": 250.50})
    data = json.loads(result)

    assert data["amount"] == 250.50


def test_reject_zero_amount():
    result = create_payment_link.invoke({"amount": 0})

    assert "greater than zero" in result.lower()


def test_reject_negative_amount():
    result = create_payment_link.invoke({"amount": -100})

    assert "greater than zero" in result.lower()


def test_payment_disabled(monkeypatch):
    monkeypatch.setattr(
        "app.tools.payment_tool._payment_config",
        lambda: {"enabled": False},
    )

    result = create_payment_link.invoke({"amount": 500})

    assert "disabled" in result.lower()


def test_reject_non_demo_mode(monkeypatch):
    monkeypatch.setattr(
        "app.tools.payment_tool._payment_config",
        lambda: {
            "enabled": True,
            "mode": "live",
            "currency": "INR",
        },
    )

    result = create_payment_link.invoke({"amount": 500})

    assert "demo" in result.lower()