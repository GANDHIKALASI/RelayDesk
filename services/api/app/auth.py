"""Authentication, session revocation, workspace RBAC, and redacted audit helpers."""

import hashlib
import hmac
import json
import secrets
from typing import Any

from fastapi import Cookie, Header, HTTPException
import psycopg

from app.db import get_conn

ROLE_LEVEL: dict[str, int] = {
    "viewer": 10,
    "reviewer": 20,
    "member": 30,
    "admin": 40,
    "owner": 50,
}

_SENSITIVE_KEYS = ("password", "token", "secret", "auth", "api_key", "key")


def new_id(prefix: str) -> str:
    """Generate a URL-safe prefixed identifier."""
    return f"{prefix}_{secrets.token_hex(8)}"


def hash_password(password: str) -> str:
    """Hash a password with PBKDF2-HMAC-SHA256 and a random 16-byte salt."""
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 210_000)
    return f"pbkdf2_sha256$210000${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str | None) -> bool:
    """Verify a password against a stored PBKDF2-HMAC-SHA256 hash."""
    if not stored:
        return False
    try:
        scheme, iters_s, salt_hex, hash_hex = stored.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        digest = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(salt_hex),
            int(iters_s),
        )
        return hmac.compare_digest(digest.hex(), hash_hex)
    except Exception:
        return False


def new_token() -> str:
    """Generate an opaque bearer/session token."""
    return secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Hash an opaque token with SHA-256 for database lookup."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def redact_dict(data: dict[str, Any] | None) -> dict[str, Any]:
    """Redact sensitive keys before writing audit records."""
    if not data:
        return {}
    out: dict[str, Any] = {}
    for k, v in data.items():
        lowered = k.lower()
        if any(s in lowered for s in _SENSITIVE_KEYS):
            out[k] = "[REDACTED]"
        elif isinstance(v, dict):
            out[k] = redact_dict(v)
        else:
            out[k] = v
    return out


def record_audit(
    conn: psycopg.Connection,
    workspace_id: str | None,
    actor_user_id: str | None,
    action: str,
    target_type: str,
    target_id: str,
    detail: dict[str, Any] | None = None,
) -> str:
    """Persist a redacted audit event."""
    audit_id = new_id("aud")
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO audit_events (id, workspace_id, actor_user_id, action, target_type, target_id, redacted_detail)
            VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
            """,
            (
                audit_id,
                workspace_id,
                actor_user_id,
                action,
                target_type,
                target_id,
                json.dumps(redact_dict(detail)),
            ),
        )
    return audit_id


def _extract_bearer(authorization: str | None, cookie_token: str | None) -> str | None:
    if authorization and authorization.lower().startswith("bearer "):
        return authorization.split(" ", 1)[1].strip()
    if cookie_token:
        return cookie_token.strip()
    return None


def get_current_user(
    authorization: str | None = Header(default=None),
    relaydesk_session: str | None = Cookie(default=None),
) -> dict[str, Any]:
    """Resolve authenticated user from an active, non-revoked session."""
    raw_token = _extract_bearer(authorization, relaydesk_session)
    if not raw_token:
        raise HTTPException(status_code=401, detail="Authentication required")

    token_digest = hash_token(raw_token)
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT s.id AS session_id, u.id AS id, u.email, u.display_name
                FROM sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = %s
                  AND s.revoked_at IS NULL
                  AND s.expires_at > NOW()
                """,
                (token_digest,),
            )
            row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=401, detail="Invalid, expired, or revoked session")
    return dict(row)


def require_workspace_role(
    conn: psycopg.Connection,
    user_id: str,
    workspace_id: str,
    min_role: str = "viewer",
) -> str:
    """Enforce server-side workspace membership and minimum role. Default to deny."""
    with conn.cursor() as cur:
        cur.execute(
            """
            SELECT role FROM memberships
            WHERE workspace_id = %s AND user_id = %s
            """,
            (workspace_id, user_id),
        )
        row = cur.fetchone()
    if not row:
        raise HTTPException(status_code=403, detail="Workspace access denied")
    role = str(row["role"])
    if ROLE_LEVEL.get(role, 0) < ROLE_LEVEL[min_role]:
        raise HTTPException(status_code=403, detail=f"Requires {min_role} role")
    return role

