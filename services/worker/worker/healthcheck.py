"""Container healthcheck for Relaydesk worker."""

import sys

import psycopg
from psycopg.rows import dict_row

from worker.main import WorkerSettings


def main() -> int:
    settings = WorkerSettings()
    try:
        with psycopg.connect(settings.database_url, row_factory=dict_row, connect_timeout=3) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT worker_id, status, last_heartbeat_at
                    FROM worker_heartbeats
                    WHERE worker_id = %s
                      AND last_heartbeat_at > NOW() - INTERVAL '30 seconds'
                    """,
                    (settings.worker_id,),
                )
                row = cur.fetchone()
                if row:
                    return 0
    except Exception as exc:
        print(f"healthcheck error: {exc}", file=sys.stderr)
        return 1
    return 1


if __name__ == "__main__":
    sys.exit(main())

