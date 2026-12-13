"""Unit tests for P01 auth, password hashing, redaction, and RBAC."""

from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException

from app.auth import hash_password, redact_dict, require_workspace_role, verify_password


def test_password_hash_and_verify() -> None:
    hashed = hash_password("correct-horse-battery-staple")
    assert hashed.startswith("pbkdf2_sha256$")
    assert verify_password("correct-horse-battery-staple", hashed) is True
    assert verify_password("wrong-password", hashed) is False
    assert verify_password("anything", None) is False


def test_redact_dict_masks_sensitive_keys() -> None:
    cleaned = redact_dict(
        {
            "email": "alice@example.com",
            "password": "secret-value",
            "invite_token": "tok_123",
            "nested": {"api_key": "sk-123", "mode": "env"},
        }
    )
    assert cleaned["email"] == "alice@example.com"
    assert cleaned["password"] == "[REDACTED]"
    assert cleaned["invite_token"] == "[REDACTED]"
    assert cleaned["nested"]["api_key"] == "[REDACTED]"
    assert cleaned["nested"]["mode"] == "env"


def test_require_workspace_role_denies_non_member() -> None:
    conn = MagicMock()
    cur = conn.cursor.return_value.__enter__.return_value
    cur.fetchone.return_value = None

    with pytest.raises(HTTPException) as exc:
        require_workspace_role(conn, "usr_1", "ws_1", "viewer")
    assert exc.value.status_code == 403


def test_require_workspace_role_enforces_hierarchy() -> None:
    conn = MagicMock()
    cur = conn.cursor.return_value.__enter__.return_value
    cur.fetchone.return_value = {"role": "viewer"}

    assert require_workspace_role(conn, "usr_1", "ws_1", "viewer") == "viewer"
    with pytest.raises(HTTPException) as exc:
        require_workspace_role(conn, "usr_1", "ws_1", "admin")
    assert exc.value.status_code == 403

