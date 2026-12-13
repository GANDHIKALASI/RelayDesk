"""P01 routes: local setup wizard, auth, workspaces, invitations, roles, secrets refs, files, events, and audit."""

import hashlib
import json
import pathlib
import re
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field

from app.auth import (
    get_current_user,
    hash_password,
    hash_token,
    new_id,
    new_token,
    record_audit,
    require_workspace_role,
    verify_password,
)
from app.config import settings
from app.db import get_conn

router = APIRouter(prefix="/v1", tags=["p01"])

RoleLiteral = Literal["owner", "admin", "member", "reviewer", "viewer"]
SecretKindLiteral = Literal["env", "vault", "local_ref"]

_SAFE_NAME_RE = re.compile(r"^[a-zA-Z0-9._-]{1,120}$")


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "workspace"


def _create_session(conn: Any, user_id: str) -> tuple[str, str]:
    raw = new_token()
    session_id = new_id("ses")
    expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.session_ttl_hours)
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO sessions (id, user_id, token_hash, expires_at)
            VALUES (%s, %s, %s, %s)
            """,
            (session_id, user_id, hash_token(raw), expires_at),
        )
    return session_id, raw


class SetupRequest(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    display_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8, max_length=200)
    workspace_name: str = Field(min_length=1, max_length=120)


class RegisterRequest(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    display_name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8, max_length=200)


class LoginRequest(BaseModel):
    email: str
    password: str


class WorkspaceCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    slug: str | None = None


class InviteCreateRequest(BaseModel):
    email: str = Field(min_length=3, max_length=200)
    role: RoleLiteral = "member"


class RoleUpdateRequest(BaseModel):
    role: RoleLiteral


class BotCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    role_summary: str = Field(min_length=1, max_length=500)


class FileCreateRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=120)
    content: str = Field(max_length=200_000)


class EventCreateRequest(BaseModel):
    kind: str = Field(min_length=1, max_length=80)
    summary: str = Field(min_length=1, max_length=500)
    payload: dict[str, Any] = Field(default_factory=dict)


class SecretRefCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    kind: SecretKindLiteral = "env"
    ref_target: str = Field(min_length=1, max_length=255)
    description: str = Field(default="", max_length=300)


# --- Setup Wizard ---


@router.get("/setup/status")
def setup_status() -> dict[str, Any]:
    """Return whether an initial user with a password has been configured."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) AS cnt FROM users WHERE password_hash IS NOT NULL")
            initialized = int(cur.fetchone()["cnt"]) > 0
    return {"initialized": initialized}


@router.post("/setup", status_code=201)
def run_setup(body: SetupRequest, response: Response) -> dict[str, Any]:
    """Local setup wizard: create initial owner user and first workspace once."""
    email = body.email.strip().lower()
    with get_conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SELECT COUNT(*) AS cnt FROM users WHERE password_hash IS NOT NULL")
                if int(cur.fetchone()["cnt"]) > 0:
                    raise HTTPException(status_code=409, detail="Instance already initialized")

                user_id = new_id("usr")
                ws_id = new_id("ws")
                ws_slug = f"{_slugify(body.workspace_name)}-{ws_id[-4:]}"
                mem_id = new_id("mem")

                cur.execute(
                    """
                    INSERT INTO users (id, email, display_name, password_hash)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (user_id, email, body.display_name.strip(), hash_password(body.password)),
                )
                cur.execute(
                    "INSERT INTO workspaces (id, slug, name) VALUES (%s, %s, %s)",
                    (ws_id, ws_slug, body.workspace_name.strip()),
                )
                cur.execute(
                    """
                    INSERT INTO memberships (id, workspace_id, user_id, role)
                    VALUES (%s, %s, %s, 'owner')
                    """,
                    (mem_id, ws_id, user_id),
                )
            _, raw_token = _create_session(conn, user_id)
            record_audit(conn, ws_id, user_id, "setup.initialized", "workspace", ws_id, {"slug": ws_slug})

    response.set_cookie("relaydesk_session", raw_token, httponly=True, samesite="lax")
    return {
        "user": {"id": user_id, "email": email, "display_name": body.display_name.strip()},
        "workspace": {"id": ws_id, "slug": ws_slug, "name": body.workspace_name.strip()},
        "token": raw_token,
    }


# --- Authentication & Sessions ---


@router.post("/auth/register", status_code=201)
def register(body: RegisterRequest, response: Response) -> dict[str, Any]:
    """Register a user and create their personal workspace."""
    email = body.email.strip().lower()
    with get_conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SELECT id FROM users WHERE email = %s", (email,))
                if cur.fetchone():
                    raise HTTPException(status_code=409, detail="Email already registered")

                user_id = new_id("usr")
                ws_id = new_id("ws")
                ws_slug = f"{_slugify(body.display_name)}-{ws_id[-4:]}"
                mem_id = new_id("mem")

                cur.execute(
                    """
                    INSERT INTO users (id, email, display_name, password_hash)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (user_id, email, body.display_name.strip(), hash_password(body.password)),
                )
                cur.execute(
                    "INSERT INTO workspaces (id, slug, name) VALUES (%s, %s, %s)",
                    (ws_id, ws_slug, f"{body.display_name.strip()}'s Workspace"),
                )
                cur.execute(
                    "INSERT INTO memberships (id, workspace_id, user_id, role) VALUES (%s, %s, %s, 'owner')",
                    (mem_id, ws_id, user_id),
                )
            _, raw_token = _create_session(conn, user_id)
            record_audit(conn, ws_id, user_id, "auth.registered", "user", user_id, {"email": email})

    response.set_cookie("relaydesk_session", raw_token, httponly=True, samesite="lax")
    return {
        "user": {"id": user_id, "email": email, "display_name": body.display_name.strip()},
        "workspace": {"id": ws_id, "slug": ws_slug},
        "token": raw_token,
    }


@router.post("/auth/login")
def login(body: LoginRequest, response: Response) -> dict[str, Any]:
    """Authenticate with email and password, returning a session token."""
    email = body.email.strip().lower()
    with get_conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT id, email, display_name, password_hash FROM users WHERE email = %s",
                    (email,),
                )
                user = cur.fetchone()
            if not user or not verify_password(body.password, user["password_hash"]):
                raise HTTPException(status_code=401, detail="Invalid email or password")
            _, raw_token = _create_session(conn, user["id"])
            record_audit(conn, None, user["id"], "auth.login", "user", user["id"], {"email": email})

    response.set_cookie("relaydesk_session", raw_token, httponly=True, samesite="lax")
    return {
        "user": {"id": user["id"], "email": user["email"], "display_name": user["display_name"]},
        "token": raw_token,
    }


@router.post("/auth/logout")
def logout(response: Response, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, str]:
    """Immediately revoke the current session."""
    with get_conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE sessions SET revoked_at = NOW() WHERE id = %s",
                    (user["session_id"],),
                )
            record_audit(conn, None, user["id"], "auth.logout", "session", user["session_id"])
    response.delete_cookie("relaydesk_session")
    return {"status": "logged_out"}


@router.get("/auth/me")
def auth_me(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    """Return current authenticated user and their workspace memberships."""
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT w.id, w.slug, w.name, m.role
                FROM memberships m
                JOIN workspaces w ON w.id = m.workspace_id
                WHERE m.user_id = %s
                ORDER BY w.created_at ASC
                """,
                (user["id"],),
            )
            workspaces = cur.fetchall()
    return {
        "user": {"id": user["id"], "email": user["email"], "display_name": user["display_name"]},
        "workspaces": workspaces,
    }


# --- Workspaces, Memberships & Invitations ---


@router.get("/workspaces")
def list_workspaces(user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT w.id, w.slug, w.name, m.role, w.created_at
                FROM memberships m
                JOIN workspaces w ON w.id = m.workspace_id
                WHERE m.user_id = %s
                ORDER BY w.created_at ASC
                """,
                (user["id"],),
            )
            rows = cur.fetchall()
    return {"workspaces": rows}


@router.post("/workspaces", status_code=201)
def create_workspace(
    body: WorkspaceCreateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    ws_id = new_id("ws")
    ws_slug = _slugify(body.slug or body.name) + f"-{ws_id[-4:]}"
    mem_id = new_id("mem")
    with get_conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "INSERT INTO workspaces (id, slug, name) VALUES (%s, %s, %s)",
                    (ws_id, ws_slug, body.name.strip()),
                )
                cur.execute(
                    "INSERT INTO memberships (id, workspace_id, user_id, role) VALUES (%s, %s, %s, 'owner')",
                    (mem_id, ws_id, user["id"]),
                )
            record_audit(conn, ws_id, user["id"], "workspace.created", "workspace", ws_id, {"slug": ws_slug})
    return {"workspace": {"id": ws_id, "slug": ws_slug, "name": body.name.strip(), "role": "owner"}}


@router.get("/workspaces/{ws_id}/members")
def list_members(ws_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "viewer")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT u.id AS user_id, u.email, u.display_name, m.role, m.created_at
                FROM memberships m
                JOIN users u ON u.id = m.user_id
                WHERE m.workspace_id = %s
                ORDER BY m.created_at ASC
                """,
                (ws_id,),
            )
            members = cur.fetchall()
    return {"members": members}


@router.post("/workspaces/{ws_id}/invitations", status_code=201)
def create_invitation(
    ws_id: str,
    body: InviteCreateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    invite_id = new_id("inv")
    raw_invite_token = new_token()
    expires_at = datetime.now(timezone.utc) + timedelta(days=7)
    email = body.email.strip().lower()
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "admin")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO invitations (id, workspace_id, email, role, token_hash, invited_by_user_id, expires_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (invite_id, ws_id, email, body.role, hash_token(raw_invite_token), user["id"], expires_at),
                )
            record_audit(
                conn,
                ws_id,
                user["id"],
                "invitation.created",
                "invitation",
                invite_id,
                {"email": email, "role": body.role, "token": raw_invite_token},
            )
    return {
        "invitation": {"id": invite_id, "workspace_id": ws_id, "email": email, "role": body.role},
        "invite_token": raw_invite_token,
    }


@router.post("/invitations/{token}/accept")
def accept_invitation(token: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    token_digest = hash_token(token)
    with get_conn() as conn:
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, workspace_id, email, role, accepted_at, revoked_at, expires_at
                    FROM invitations
                    WHERE token_hash = %s
                    """,
                    (token_digest,),
                )
                inv = cur.fetchone()
                if not inv or inv["revoked_at"] is not None or inv["accepted_at"] is not None:
                    raise HTTPException(status_code=404, detail="Invitation invalid or already used")
                if inv["expires_at"] <= datetime.now(timezone.utc):
                    raise HTTPException(status_code=410, detail="Invitation expired")

                mem_id = new_id("mem")
                cur.execute(
                    """
                    INSERT INTO memberships (id, workspace_id, user_id, role)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (workspace_id, user_id) DO UPDATE SET role = EXCLUDED.role
                    """,
                    (mem_id, inv["workspace_id"], user["id"], inv["role"]),
                )
                cur.execute(
                    "UPDATE invitations SET accepted_by_user_id = %s, accepted_at = NOW() WHERE id = %s",
                    (user["id"], inv["id"]),
                )
            record_audit(
                conn,
                inv["workspace_id"],
                user["id"],
                "invitation.accepted",
                "membership",
                user["id"],
                {"role": inv["role"]},
            )
    return {"workspace_id": inv["workspace_id"], "role": inv["role"]}


@router.patch("/workspaces/{ws_id}/members/{target_user_id}/role")
def update_member_role(
    ws_id: str,
    target_user_id: str,
    body: RoleUpdateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "admin")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE memberships SET role = %s WHERE workspace_id = %s AND user_id = %s RETURNING role",
                    (body.role, ws_id, target_user_id),
                )
                row = cur.fetchone()
                if not row:
                    raise HTTPException(status_code=404, detail="Member not found")
            record_audit(
                conn,
                ws_id,
                user["id"],
                "member.role_updated",
                "membership",
                target_user_id,
                {"role": body.role},
            )
    return {"user_id": target_user_id, "role": body.role}


@router.delete("/workspaces/{ws_id}/members/{target_user_id}")
def revoke_member(
    ws_id: str,
    target_user_id: str,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, str]:
    """Revoke workspace membership immediately."""
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "admin")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM memberships WHERE workspace_id = %s AND user_id = %s RETURNING id",
                    (ws_id, target_user_id),
                )
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail="Member not found")
            record_audit(conn, ws_id, user["id"], "member.revoked", "membership", target_user_id)
    return {"status": "revoked", "user_id": target_user_id}


# --- Scoped Bots, Files, Events, Secret References, and Audit ---


@router.get("/workspaces/{ws_id}/bots")
def list_bots(ws_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "viewer")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, workspace_id, slug, name, role_summary, status, created_by_user_id, created_at
                FROM bots
                WHERE workspace_id = %s
                ORDER BY created_at DESC
                """,
                (ws_id,),
            )
            bots = cur.fetchall()
    return {"bots": bots}


@router.post("/workspaces/{ws_id}/bots", status_code=201)
def create_bot(
    ws_id: str,
    body: BotCreateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    bot_id = new_id("bot")
    slug = f"{_slugify(body.name)}-{bot_id[-4:]}"
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "member")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO bots (id, workspace_id, slug, name, role_summary, status, created_by_user_id)
                    VALUES (%s, %s, %s, %s, %s, 'ready', %s)
                    """,
                    (bot_id, ws_id, slug, body.name.strip(), body.role_summary.strip(), user["id"]),
                )
            record_audit(conn, ws_id, user["id"], "bot.created", "bot", bot_id, {"slug": slug})
    return {"bot": {"id": bot_id, "workspace_id": ws_id, "slug": slug, "name": body.name.strip()}}


@router.get("/workspaces/{ws_id}/files")
def list_files(ws_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "viewer")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, workspace_id, filename, size_bytes, sha256, uploaded_by_user_id, created_at
                FROM workspace_files
                WHERE workspace_id = %s
                ORDER BY created_at DESC
                """,
                (ws_id,),
            )
            files = cur.fetchall()
    return {"files": files}


@router.post("/workspaces/{ws_id}/files", status_code=201)
def upload_file(
    ws_id: str,
    body: FileCreateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    if not _SAFE_NAME_RE.match(body.filename):
        raise HTTPException(status_code=400, detail="Invalid filename")

    raw_bytes = body.content.encode("utf-8")
    digest = hashlib.sha256(raw_bytes).hexdigest()
    ws_dir = (pathlib.Path(settings.relaydesk_storage_dir) / ws_id).resolve()
    ws_dir.mkdir(parents=True, exist_ok=True)
    target = (ws_dir / body.filename).resolve()
    if target.parent != ws_dir:
        raise HTTPException(status_code=400, detail="Invalid storage path")
    target.write_bytes(raw_bytes)

    file_id = new_id("fil")
    rel_path = f"{ws_id}/{body.filename}"
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "member")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO workspace_files (id, workspace_id, uploaded_by_user_id, filename, storage_rel_path, size_bytes, sha256)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (workspace_id, filename)
                    DO UPDATE SET size_bytes = EXCLUDED.size_bytes, sha256 = EXCLUDED.sha256, uploaded_by_user_id = EXCLUDED.uploaded_by_user_id
                    RETURNING id
                    """,
                    (file_id, ws_id, user["id"], body.filename, rel_path, len(raw_bytes), digest),
                )
                saved_id = str(cur.fetchone()["id"])
            record_audit(conn, ws_id, user["id"], "file.uploaded", "file", saved_id, {"filename": body.filename})
    return {"file": {"id": saved_id, "workspace_id": ws_id, "filename": body.filename, "size_bytes": len(raw_bytes)}}


@router.get("/workspaces/{ws_id}/events")
def list_events(ws_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "viewer")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, workspace_id, kind, summary, payload_json, actor_user_id, created_at
                FROM events
                WHERE workspace_id = %s
                ORDER BY created_at DESC
                LIMIT 100
                """,
                (ws_id,),
            )
            events = cur.fetchall()
    return {"events": events}


@router.post("/workspaces/{ws_id}/events", status_code=201)
def create_event(
    ws_id: str,
    body: EventCreateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    event_id = new_id("evt")
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "member")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO events (id, workspace_id, actor_user_id, kind, summary, payload_json)
                    VALUES (%s, %s, %s, %s, %s, %s::jsonb)
                    """,
                    (event_id, ws_id, user["id"], body.kind.strip(), body.summary.strip(), json.dumps(body.payload)),
                )
            record_audit(conn, ws_id, user["id"], "event.created", "event", event_id, {"kind": body.kind})
    return {"event": {"id": event_id, "workspace_id": ws_id, "kind": body.kind, "summary": body.summary}}


@router.get("/workspaces/{ws_id}/secrets")
def list_secret_refs(ws_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    """List secret references (metadata only, never raw secret values)."""
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "admin")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, workspace_id, name, kind, ref_target, description, revoked_at, created_at
                FROM secret_refs
                WHERE workspace_id = %s AND revoked_at IS NULL
                ORDER BY created_at DESC
                """,
                (ws_id,),
            )
            refs = cur.fetchall()
    return {"secrets": refs}


@router.post("/workspaces/{ws_id}/secrets", status_code=201)
def create_secret_ref(
    ws_id: str,
    body: SecretRefCreateRequest,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, Any]:
    ref_id = new_id("sec")
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "admin")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO secret_refs (id, workspace_id, name, kind, ref_target, description, created_by_user_id)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    (ref_id, ws_id, body.name.strip(), body.kind, body.ref_target.strip(), body.description.strip(), user["id"]),
                )
            record_audit(
                conn,
                ws_id,
                user["id"],
                "secret_ref.created",
                "secret_ref",
                ref_id,
                {"name": body.name, "kind": body.kind},
            )
    return {"secret": {"id": ref_id, "workspace_id": ws_id, "name": body.name.strip(), "kind": body.kind}}


@router.delete("/workspaces/{ws_id}/secrets/{ref_id}")
def revoke_secret_ref(
    ws_id: str,
    ref_id: str,
    user: dict[str, Any] = Depends(get_current_user),
) -> dict[str, str]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "admin")
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "UPDATE secret_refs SET revoked_at = NOW() WHERE id = %s AND workspace_id = %s AND revoked_at IS NULL RETURNING id",
                    (ref_id, ws_id),
                )
                if not cur.fetchone():
                    raise HTTPException(status_code=404, detail="Secret reference not found")
            record_audit(conn, ws_id, user["id"], "secret_ref.revoked", "secret_ref", ref_id)
    return {"status": "revoked", "id": ref_id}


@router.get("/workspaces/{ws_id}/audit")
def list_audit_events(ws_id: str, user: dict[str, Any] = Depends(get_current_user)) -> dict[str, Any]:
    with get_conn() as conn:
        require_workspace_role(conn, user["id"], ws_id, "reviewer")
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT id, workspace_id, actor_user_id, action, target_type, target_id, redacted_detail, created_at
                FROM audit_events
                WHERE workspace_id = %s
                ORDER BY created_at DESC
                LIMIT 100
                """,
                (ws_id,),
            )
            audit = cur.fetchall()
    return {"audit_events": audit}

