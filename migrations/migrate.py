"""Reversible SQL migration runner for Relaydesk."""

import argparse
import os
import pathlib
import sys

import psycopg

MIGRATIONS_DIR = pathlib.Path(__file__).resolve().parent


def get_database_url() -> str:
    return os.environ.get(
        "DATABASE_URL",
        "postgresql://relaydesk:relaydesk_dev_password@localhost:5432/relaydesk",
    )


def ensure_migrations_table(conn: psycopg.Connection) -> None:
    with conn.cursor() as cur:
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS schema_migrations (
                version TEXT PRIMARY KEY,
                applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
            """
        )
    conn.commit()


def list_up_migrations() -> list[tuple[str, pathlib.Path]]:
    files = sorted(MIGRATIONS_DIR.glob("*.up.sql"))
    return [(f.name.removesuffix(".up.sql"), f) for f in files]


def applied_versions(conn: psycopg.Connection) -> list[str]:
    with conn.cursor() as cur:
        cur.execute("SELECT version FROM schema_migrations ORDER BY version ASC")
        return [row[0] for row in cur.fetchall()]


def migrate_up(conn: psycopg.Connection) -> list[str]:
    ensure_migrations_table(conn)
    already = set(applied_versions(conn))
    applied_now: list[str] = []
    for version, path in list_up_migrations():
        if version in already:
            continue
        sql = path.read_text(encoding="utf-8")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(sql)
                cur.execute("INSERT INTO schema_migrations (version) VALUES (%s)", (version,))
        applied_now.append(version)
        print(f"applied: {version}")
    if not applied_now:
        print("up-to-date")
    return applied_now


def migrate_down(conn: psycopg.Connection, steps: int = 1) -> list[str]:
    ensure_migrations_table(conn)
    applied = applied_versions(conn)
    if not applied:
        print("no migrations to roll back")
        return []
    to_revert = list(reversed(applied))[:steps]
    reverted: list[str] = []
    for version in to_revert:
        down_path = MIGRATIONS_DIR / f"{version}.down.sql"
        if not down_path.exists():
            raise FileNotFoundError(f"Missing down migration: {down_path}")
        sql = down_path.read_text(encoding="utf-8")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(sql)
                cur.execute("DELETE FROM schema_migrations WHERE version = %s", (version,))
        reverted.append(version)
        print(f"reverted: {version}")
    return reverted


def migrate_status(conn: psycopg.Connection) -> None:
    ensure_migrations_table(conn)
    applied = set(applied_versions(conn))
    for version, _ in list_up_migrations():
        state = "applied" if version in applied else "pending"
        print(f"{version}: {state}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Relaydesk SQL migration runner")
    parser.add_argument("command", choices=["up", "down", "status"])
    parser.add_argument("--steps", type=int, default=1, help="Number of migrations to roll back")
    args = parser.parse_args()

    with psycopg.connect(get_database_url()) as conn:
        if args.command == "up":
            migrate_up(conn)
        elif args.command == "down":
            migrate_down(conn, steps=args.steps)
        elif args.command == "status":
            migrate_status(conn)
    return 0


if __name__ == "__main__":
    sys.exit(main())

