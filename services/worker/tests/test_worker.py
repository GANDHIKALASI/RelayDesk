"""Unit tests for Relaydesk worker."""

from unittest.mock import MagicMock

from worker.main import claim_next_job, record_heartbeat


def test_record_heartbeat_executes_upsert_and_commits() -> None:
    conn = MagicMock()
    cur = conn.cursor.return_value.__enter__.return_value

    record_heartbeat(conn, "worker-test-1", "idle")

    cur.execute.assert_called_once()
    sql, params = cur.execute.call_args[0]
    assert "INSERT INTO worker_heartbeats" in sql
    assert params == ("worker-test-1", "idle")
    conn.commit.assert_called_once()


def test_claim_next_job_uses_skip_locked_and_returns_row() -> None:
    conn = MagicMock()
    cur = conn.cursor.return_value.__enter__.return_value
    cur.fetchone.return_value = {"id": "job-1", "kind": "demo"}

    row = claim_next_job(conn, "worker-test-1", 30)

    assert row == {"id": "job-1", "kind": "demo"}
    sql, params = cur.execute.call_args[0]
    assert "FOR UPDATE SKIP LOCKED" in sql
    assert params == ("worker-test-1", "30")
    conn.commit.assert_called_once()

