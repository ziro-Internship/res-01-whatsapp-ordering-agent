
import pytest
from fastapi.testclient import TestClient

import app.api as api
from app.graph import build_graph
from app.llm import OfflineLLM


@pytest.fixture(autouse=True)
def use_offline_graph(monkeypatch):
    """Use OfflineLLM for predictable API tests."""
    test_graph = build_graph(llm=OfflineLLM())
    monkeypatch.setattr(api, "graph", test_graph)


client = TestClient(api.app)


def test_health():
    assert client.get("/health").json() == {"ok": True}


def test_chat_and_approve():
    r = client.post(
        "/chat",
        json={
            "thread_id": "api1",
            "message": "send Asha: meeting at 5",
        },
    ).json()

    assert r["pending_action"]["name"] == "send_message"

    r = client.post(
        "/approve",
        json={"thread_id": "api1", "approve": True},
    ).json()

    assert "(demo) message to Asha" in r["reply"]


def test_approval_without_pending_action():
    r = client.post(
        "/approve",
        json={"thread_id": "no-pending-action", "approve": True},
    )

    assert r.status_code == 200
    assert r.json()["reply"] == "No pending action to approve."


def test_chat_rejects_blank_message():
    r = client.post(
        "/chat",
        json={"thread_id": "api2", "message": "   "},
    )

    assert r.status_code == 422


def test_chat_rejects_blank_thread_id():
    r = client.post(
        "/chat",
        json={"thread_id": "   ", "message": "Hello"},
    )

    assert r.status_code == 422


def test_reject_pending_message():
    client.post(
        "/chat",
        json={
            "thread_id": "reject-test",
            "message": "send Ravi: your order is ready",
        },
    )

    r = client.post(
        "/approve",
        json={
            "thread_id": "reject-test",
            "approve": False,
        },
    )

    assert r.status_code == 200
    assert r.json()["reply"] == "Okay, I won't do that."
    assert r.json()["pending_action"] is None


def test_chat_rejects_missing_message():
    r = client.post(
        "/chat",
        json={"thread_id": "missing-message"},
    )

    assert r.status_code == 422


def test_chat_rejects_long_message():
    r = client.post(
        "/chat",
        json={
            "thread_id": "long-message",
            "message": "A" * 4001,
        },
    )

    assert r.status_code == 422


def test_chat_rejects_long_thread_id():
    r = client.post(
        "/chat",
        json={
            "thread_id": "A" * 101,
            "message": "Hello",
        },
    )

    assert r.status_code == 422


def test_homepage():
    r = client.get("/")

    assert r.status_code == 200
    assert "text/html" in r.headers["content-type"]
