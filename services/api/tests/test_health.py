"""Unit tests for Relaydesk API health endpoints."""

from contextlib import contextmanager
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz_returns_ok() -> None:
    resp = client.get("/healthz")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["service"] == "api"


def test_readyz_returns_ready_when_db_ok() -> None:
    mock_cur = MagicMock()
    mock_cur.fetchone.side_effect = [{"ok": 1}, {"has_migrations": True}, {"cnt": 1}]
    mock_conn = MagicMock()
    mock_conn.cursor.return_value.__enter__.return_value = mock_cur

    @contextmanager
    def fake_get_conn():
        yield mock_conn

    with patch("app.main.get_conn", fake_get_conn):
        resp = client.get("/readyz")

    assert resp.status_code == 200
    assert resp.json()["status"] == "ready"
    assert resp.json()["migrations_applied"] == 1


def test_readyz_returns_503_when_db_down() -> None:
    @contextmanager
    def failing_conn():
        raise RuntimeError("connection refused")
        yield  # pragma: no cover

    with patch("app.main.get_conn", failing_conn):
        resp = client.get("/readyz")

    assert resp.status_code == 503

