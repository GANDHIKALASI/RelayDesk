"""FastAPI entrypoint for Relaydesk API."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.db import get_conn
from app.routes_p01 import router as p01_router

app = FastAPI(
    title="Relaydesk API",
    version="0.1.0",
    description="Local-first AI teammate platform control plane.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(p01_router)


@app.get("/healthz")
def healthz() -> dict[str, str]:
    """Liveness probe."""
    return {"status": "ok", "service": "api", "env": settings.relaydesk_env}


@app.get("/readyz")
def readyz() -> dict[str, object]:
    """Readiness probe verifying PostgreSQL connectivity and migrations."""
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 AS ok")
                cur.fetchone()
                cur.execute(
                    """
                    SELECT EXISTS (
                        SELECT 1 FROM information_schema.tables
                        WHERE table_schema = 'public' AND table_name = 'schema_migrations'
                    ) AS has_migrations
                    """
                )
                has_migrations = bool(cur.fetchone()["has_migrations"])
                applied = 0
                if has_migrations:
                    cur.execute("SELECT COUNT(*) AS cnt FROM schema_migrations")
                    applied = int(cur.fetchone()["cnt"])
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"database unavailable: {exc}") from exc

    return {
        "status": "ready",
        "service": "api",
        "database": "ok",
        "migrations_applied": applied,
    }


@app.get("/v1/demo/summary")
def demo_summary() -> dict[str, object]:
    """Return seeded workspace, bots, and worker heartbeats for P00 verification."""
    try:
        with get_conn() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT id, slug, name, created_at FROM workspaces ORDER BY created_at ASC LIMIT 5")
                workspaces = cur.fetchall()
                cur.execute("SELECT id, workspace_id, slug, name, role_summary, status FROM bots ORDER BY created_at ASC LIMIT 10")
                bots = cur.fetchall()
                cur.execute("SELECT id, workspace_id, bot_id, goal, status, created_at FROM runs ORDER BY created_at DESC LIMIT 5")
                runs = cur.fetchall()
                cur.execute(
                    "SELECT worker_id, status, last_heartbeat_at FROM worker_heartbeats ORDER BY last_heartbeat_at DESC LIMIT 5"
                )
                workers = cur.fetchall()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"failed to load demo summary: {exc}") from exc

    return {
        "workspaces": workspaces,
        "bots": bots,
        "runs": runs,
        "workers": workers,
    }

