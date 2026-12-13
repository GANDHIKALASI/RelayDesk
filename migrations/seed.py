"""Idempotent demo seed for Relaydesk P00."""

import os
import sys

import psycopg


def get_database_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql://relaydesk:relaydesk_dev_password@localhost:5432/relaydesk",
    )


def seed(conn: psycopg.Connection) -> None:
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO workspaces (id, slug, name)
                VALUES ('ws_demo', 'local-demo', 'Local Demo Workspace')
                ON CONFLICT (id) DO NOTHING
                """
            )
            cur.execute(
                """
                INSERT INTO users (id, email, display_name)
                VALUES ('usr_demo_owner', 'owner@relaydesk.local', 'Demo Owner')
                ON CONFLICT (id) DO NOTHING
                """
            )
            cur.execute(
                """
                INSERT INTO memberships (id, workspace_id, user_id, role)
                VALUES ('mem_demo_owner', 'ws_demo', 'usr_demo_owner', 'owner')
                ON CONFLICT (id) DO NOTHING
                """
            )
            cur.execute(
                """
                INSERT INTO bots (id, workspace_id, slug, name, role_summary, status)
                VALUES (
                    'bot_launch',
                    'ws_demo',
                    'launch-bot',
                    'Launch Bot',
                    'Reviews product briefs, detects claim conflicts, and prepares release packs for approval.',
                    'ready'
                )
                ON CONFLICT (id) DO NOTHING
                """
            )
            cur.execute(
                """
                INSERT INTO runs (id, workspace_id, bot_id, initiated_by_user_id, goal, status, idempotency_key)
                VALUES (
                    'run_demo_001',
                    'ws_demo',
                    'bot_launch',
                    'usr_demo_owner',
                    'Sample: verify local workspace setup and readiness',
                    'succeeded',
                    'seed-demo-001'
                )
                ON CONFLICT (id) DO NOTHING
                """
            )
    print("seeded demo workspace, user, bot, and sample run")


def main() -> int:
    with psycopg.connect(get_database_url()) as conn:
        seed(conn)
    return 0


if __name__ == "__main__":
    sys.exit(main())

