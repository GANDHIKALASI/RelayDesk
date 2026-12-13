"""Live integration test for P01: cross-workspace isolation, RBAC, and immediate revocation."""

import os
import uuid

import httpx

BASE_URL = os.environ.get("RELAYDESK_API_URL", "http://127.0.0.1:8000")


def test_cross_workspace_isolation_and_revocation() -> None:
    suffix = uuid.uuid4().hex[:8]
    with httpx.Client(base_url=BASE_URL, timeout=10.0) as client:
        # 1. Register two separate users (each gets an isolated personal workspace)
        r_a = client.post(
            "/v1/auth/register",
            json={
                "email": f"alice-{suffix}@relaydesk.local",
                "display_name": "Alice",
                "password": "alice-password-123",
            },
        )
        assert r_a.status_code == 201, r_a.text
        alice_token = r_a.json()["token"]
        ws_a = r_a.json()["workspace"]["id"]
        alice_hdr = {"Authorization": f"Bearer {alice_token}"}

        r_b = client.post(
            "/v1/auth/register",
            json={
                "email": f"bob-{suffix}@relaydesk.local",
                "display_name": "Bob",
                "password": "bob-password-123",
            },
        )
        assert r_b.status_code == 201, r_b.text
        bob_token = r_b.json()["token"]
        bob_id = r_b.json()["user"]["id"]
        bob_hdr = {"Authorization": f"Bearer {bob_token}"}

        # 2. Alice creates a bot, file, event, and secret ref in ws_a
        assert (
            client.post(
                f"/v1/workspaces/{ws_a}/bots",
                headers=alice_hdr,
                json={"name": "Alpha Bot", "role_summary": "Private workspace bot"},
            ).status_code
            == 201
        )
        assert (
            client.post(
                f"/v1/workspaces/{ws_a}/files",
                headers=alice_hdr,
                json={"filename": "brief.txt", "content": "confidential 40h brief"},
            ).status_code
            == 201
        )
        assert (
            client.post(
                f"/v1/workspaces/{ws_a}/events",
                headers=alice_hdr,
                json={"kind": "note", "summary": "private workspace event"},
            ).status_code
            == 201
        )
        assert (
            client.post(
                f"/v1/workspaces/{ws_a}/secrets",
                headers=alice_hdr,
                json={"name": "OPENAI_KEY", "kind": "env", "ref_target": "OPENAI_API_KEY"},
            ).status_code
            == 201
        )

        # 3. Bob CANNOT read or write Alice's files, events, bots, secrets, or audit log
        for path in [
            f"/v1/workspaces/{ws_a}/files",
            f"/v1/workspaces/{ws_a}/events",
            f"/v1/workspaces/{ws_a}/bots",
            f"/v1/workspaces/{ws_a}/secrets",
            f"/v1/workspaces/{ws_a}/audit",
        ]:
            assert client.get(path, headers=bob_hdr).status_code == 403, f"Expected 403 for {path}"

        assert (
            client.post(
                f"/v1/workspaces/{ws_a}/bots",
                headers=bob_hdr,
                json={"name": "Intruder", "role_summary": "nope"},
            ).status_code
            == 403
        )

        # 4. Alice invites Bob as viewer; Bob accepts
        inv = client.post(
            f"/v1/workspaces/{ws_a}/invitations",
            headers=alice_hdr,
            json={"email": f"bob-{suffix}@relaydesk.local", "role": "viewer"},
        )
        assert inv.status_code == 201, inv.text
        invite_token = inv.json()["invite_token"]

        acc = client.post(f"/v1/invitations/{invite_token}/accept", headers=bob_hdr)
        assert acc.status_code == 200, acc.text

        # Bob as viewer can read files/events/bots, but cannot create bots or read secrets
        assert len(client.get(f"/v1/workspaces/{ws_a}/files", headers=bob_hdr).json()["files"]) == 1
        assert len(client.get(f"/v1/workspaces/{ws_a}/events", headers=bob_hdr).json()["events"]) == 1
        assert len(client.get(f"/v1/workspaces/{ws_a}/bots", headers=bob_hdr).json()["bots"]) == 1
        assert client.get(f"/v1/workspaces/{ws_a}/secrets", headers=bob_hdr).status_code == 403
        assert (
            client.post(
                f"/v1/workspaces/{ws_a}/bots",
                headers=bob_hdr,
                json={"name": "Viewer Bot", "role_summary": "denied"},
            ).status_code
            == 403
        )

        # 5. Alice revokes Bob's membership -> takes effect immediately
        rev = client.delete(f"/v1/workspaces/{ws_a}/members/{bob_id}", headers=alice_hdr)
        assert rev.status_code == 200, rev.text

        for path in [
            f"/v1/workspaces/{ws_a}/files",
            f"/v1/workspaces/{ws_a}/events",
            f"/v1/workspaces/{ws_a}/bots",
        ]:
            assert client.get(path, headers=bob_hdr).status_code == 403, f"Revocation failed for {path}"

        # 6. Audit log recorded actions and redacted token
        audit_rows = client.get(f"/v1/workspaces/{ws_a}/audit", headers=alice_hdr).json()["audit_events"]
        assert any(row["action"] == "member.revoked" for row in audit_rows)
        inv_audits = [row for row in audit_rows if row["action"] == "invitation.created"]
        assert inv_audits and inv_audits[0]["redacted_detail"]["token"] == "[REDACTED]"

        # 7. Session logout revokes token immediately
        assert client.post("/v1/auth/logout", headers=alice_hdr).status_code == 200
        assert client.get("/v1/auth/me", headers=alice_hdr).status_code == 401

