"""Postgres-backed durable worker loop with lease heartbeats."""

import argparse
import logging
import signal
import sys
import time
from typing import Optional

import psycopg
from psycopg.rows import dict_row
from pydantic_settings import BaseSettings, SettingsConfigDict

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [worker] %(message)s",
)
logger = logging.getLogger("relaydesk.worker")


class WorkerSettings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql://relaydesk:relaydesk_dev_password@localhost:5432/relaydesk"
    worker_id: str = "worker-local-1"
    worker_poll_interval_seconds: float = 2.0
    worker_lease_seconds: int = 30


_running = True


def _handle_signal(signum: int, _frame: object) -> None:
    logger.info("Received signal %s, shutting down gracefully", signum)
    global _running
    _running = False


def record_heartbeat(conn: psycopg.Connection, worker_id: str, status: str = "idle") -> None:
    """Upsert worker heartbeat timestamp in PostgreSQL."""
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO worker_heartbeats (worker_id, status, last_heartbeat_at)
            VALUES (%s, %s, NOW())
            ON CONFLICT (worker_id)
            DO UPDATE SET status = EXCLUDED.status, last_heartbeat_at = NOW()
            """,
            (worker_id, status),
        )
    conn.commit()


def claim_next_job(conn: psycopg.Connection, worker_id: str, lease_seconds: int) -> Optional[dict]:
    """Transactionally claim one queued or expired-lease job using SKIP LOCKED."""
    with conn.cursor() as cur:
        cur.execute(
            """
            WITH candidate AS (
                SELECT id
                FROM jobs
                WHERE status = 'queued'
                   OR (status = 'running' AND lease_expires_at < NOW())
                ORDER BY created_at ASC
                FOR UPDATE SKIP LOCKED
                LIMIT 1
            )
            UPDATE jobs
            SET status = 'running',
                lease_owner = %s,
                lease_expires_at = NOW() + (%s || ' seconds')::interval,
                attempts = attempts + 1,
                updated_at = NOW()
            FROM candidate
            WHERE jobs.id = candidate.id
            RETURNING jobs.*
            """,
            (worker_id, str(lease_seconds)),
        )
        row = cur.fetchone()
    conn.commit()
    return row


def complete_job(conn: psycopg.Connection, job_id: str, result: dict) -> None:
    """Mark a claimed job as succeeded."""
    with conn.cursor() as cur:
        cur.execute(
            """
            UPDATE jobs
            SET status = 'succeeded',
                lease_owner = NULL,
                lease_expires_at = NULL,
                updated_at = NOW()
            WHERE id = %s
            """,
            (job_id,),
        )
    conn.commit()
    logger.info("Completed job %s (%s)", job_id, result.get("kind", "noop"))


def run_tick(settings: WorkerSettings) -> bool:
    """Run one heartbeat + job poll cycle. Returns True if DB was reachable."""
    try:
        with psycopg.connect(settings.database_url, row_factory=dict_row, connect_timeout=3) as conn:
            record_heartbeat(conn, settings.worker_id, "polling")
            job = claim_next_job(conn, settings.worker_id, settings.worker_lease_seconds)
            if job:
                record_heartbeat(conn, settings.worker_id, f"running:{job['id']}")
                complete_job(conn, str(job["id"]), {"kind": job.get("kind", "demo")})
            record_heartbeat(conn, settings.worker_id, "idle")
        return True
    except psycopg.errors.UndefinedTable:
        logger.warning("Tables not migrated yet; waiting before next poll")
        return False
    except Exception as exc:
        logger.error("Worker tick failed: %s", exc)
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Relaydesk durable worker")
    parser.add_argument("--once", action="store_true", help="Run a single tick and exit")
    args = parser.parse_args()

    settings = WorkerSettings()
    signal.signal(signal.SIGTERM, _handle_signal)
    signal.signal(signal.SIGINT, _handle_signal)

    logger.info("Starting worker %s (poll=%ss)", settings.worker_id, settings.worker_poll_interval_seconds)

    if args.once:
        ok = run_tick(settings)
        return 0 if ok else 1

    while _running:
        run_tick(settings)
        time.sleep(settings.worker_poll_interval_seconds)

    logger.info("Worker %s stopped", settings.worker_id)
    return 0


if __name__ == "__main__":
    sys.exit(main())

