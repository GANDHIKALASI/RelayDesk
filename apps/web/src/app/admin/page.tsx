"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

interface Workspace {
  id: string;
  slug: string;
  name: string;
  role: string;
}

interface Member {
  user_id: string;
  email: string;
  display_name: string;
  role: string;
}

interface SecretRef {
  id: string;
  name: string;
  kind: string;
  ref_target: string;
}

interface AuditEvent {
  id: string;
  action: string;
  target_type: string;
  target_id: string;
  created_at: string;
}

export default function AdminPage() {
  const [token, setToken] = useState<string | null>(null);
  const [userEmail, setUserEmail] = useState<string | null>(null);
  const [workspaces, setWorkspaces] = useState<Workspace[]>([]);
  const [activeWs, setActiveWs] = useState<string>("");
  const [members, setMembers] = useState<Member[]>([]);
  const [secrets, setSecrets] = useState<SecretRef[]>([]);
  const [audit, setAudit] = useState<AuditEvent[]>([]);
  const [inviteEmail, setInviteEmail] = useState("");
  const [inviteRole, setInviteRole] = useState("member");
  const [lastInviteToken, setLastInviteToken] = useState<string | null>(null);
  const [secName, setSecName] = useState("");
  const [secTarget, setSecTarget] = useState("");
  const [statusMsg, setStatusMsg] = useState<string | null>(null);

  const authHeaders = useCallback((): Record<string, string> => {
    const h: Record<string, string> = { "Content-Type": "application/json" };
    if (token) h.Authorization = `Bearer ${token}`;
    return h;
  }, [token]);

  useEffect(() => {
    const saved = localStorage.getItem("relaydesk_token");
    setToken(saved);
  }, []);

  const loadMe = useCallback(async () => {
    const res = await fetch(`${API}/v1/auth/me`, {
      headers: authHeaders(),
      credentials: "include",
    });
    if (!res.ok) {
      setUserEmail(null);
      return;
    }
    const data = await res.json();
    setUserEmail(data.user.email);
    setWorkspaces(data.workspaces || []);
    if (!activeWs && data.workspaces?.length > 0) {
      setActiveWs(data.workspaces[0].id);
    }
  }, [activeWs, authHeaders]);

  const loadWorkspaceDetails = useCallback(
    async (wsId: string) => {
      if (!wsId) return;
      const [mRes, sRes, aRes] = await Promise.all([
        fetch(`${API}/v1/workspaces/${wsId}/members`, { headers: authHeaders(), credentials: "include" }),
        fetch(`${API}/v1/workspaces/${wsId}/secrets`, { headers: authHeaders(), credentials: "include" }),
        fetch(`${API}/v1/workspaces/${wsId}/audit`, { headers: authHeaders(), credentials: "include" }),
      ]);
      if (mRes.ok) setMembers((await mRes.json()).members || []);
      if (sRes.ok) setSecrets((await sRes.json()).secrets || []);
      else setSecrets([]);
      if (aRes.ok) setAudit((await aRes.json()).audit_events || []);
      else setAudit([]);
    },
    [authHeaders]
  );

  useEffect(() => {
    if (token !== null) {
      loadMe();
    }
  }, [token, loadMe]);

  useEffect(() => {
    if (activeWs) {
      loadWorkspaceDetails(activeWs);
    }
  }, [activeWs, loadWorkspaceDetails]);

  async function handleInvite(e: React.FormEvent) {
    e.preventDefault();
    setStatusMsg(null);
    const res = await fetch(`${API}/v1/workspaces/${activeWs}/invitations`, {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
      body: JSON.stringify({ email: inviteEmail, role: inviteRole }),
    });
    const data = await res.json();
    if (!res.ok) {
      setStatusMsg(data.detail || "Invite failed");
      return;
    }
    setLastInviteToken(data.invite_token);
    setInviteEmail("");
    loadWorkspaceDetails(activeWs);
  }

  async function handleRevokeMember(userId: string) {
    const res = await fetch(`${API}/v1/workspaces/${activeWs}/members/${userId}`, {
      method: "DELETE",
      headers: authHeaders(),
      credentials: "include",
    });
    if (res.ok) {
      setStatusMsg(`Revoked member ${userId}`);
      loadWorkspaceDetails(activeWs);
    }
  }

  async function handleAddSecret(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`${API}/v1/workspaces/${activeWs}/secrets`, {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
      body: JSON.stringify({ name: secName, kind: "env", ref_target: secTarget }),
    });
    if (res.ok) {
      setSecName("");
      setSecTarget("");
      loadWorkspaceDetails(activeWs);
    }
  }

  async function handleLogout() {
    await fetch(`${API}/v1/auth/logout`, {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
    });
    localStorage.removeItem("relaydesk_token");
    setToken(null);
    setUserEmail(null);
  }

  return (
    <main className="container">
      <header className="header">
        <Link href="/" className="wordmark">
          Relaydesk
        </Link>
        <nav className="nav-links">
          <Link href="/setup">Setup</Link>
          <Link href="/login">Login</Link>
        </nav>
        {userEmail ? (
          <button type="button" className="btn-secondary" onClick={handleLogout}>
            Sign out ({userEmail})
          </button>
        ) : (
          <Link href="/login" className="btn-primary">
            Sign in
          </Link>
        )}
      </header>

      {!userEmail ? (
        <div className="notice">
          Not signed in. <Link href="/login">Sign in</Link> or run <Link href="/setup">Setup</Link>.
        </div>
      ) : (
        <>
          <div style={{ marginBottom: 24, maxWidth: 360 }}>
            <label className="field">
              Active Workspace
              <select
                className="select"
                value={activeWs}
                onChange={(e) => setActiveWs(e.target.value)}
              >
                {workspaces.map((w) => (
                  <option key={w.id} value={w.id}>
                    {w.name} ({w.role})
                  </option>
                ))}
              </select>
            </label>
          </div>

          {statusMsg && <div className="notice">{statusMsg}</div>}
          {lastInviteToken && (
            <div className="notice">
              Invitation token created: <span className="mono">{lastInviteToken}</span>
            </div>
          )}

          <section className="grid">
            <article className="card">
              <h2>Members &amp; Revocation</h2>
              <ul>
                {members.map((m) => (
                  <li key={m.user_id} style={{ display: "flex", justifyContent: "space-between", gap: 8 }}>
                    <span>
                      {m.display_name} <span className="mono">({m.role})</span>
                    </span>
                    <button
                      type="button"
                      className="btn-secondary"
                      style={{ padding: "2px 8px", fontSize: 12 }}
                      onClick={() => handleRevokeMember(m.user_id)}
                    >
                      Revoke
                    </button>
                  </li>
                ))}
              </ul>
              <form onSubmit={handleInvite} className="form-stack" style={{ marginTop: 16 }}>
                <input
                  className="input"
                  type="email"
                  placeholder="Invite email"
                  required
                  value={inviteEmail}
                  onChange={(e) => setInviteEmail(e.target.value)}
                />
                <select
                  className="select"
                  value={inviteRole}
                  onChange={(e) => setInviteRole(e.target.value)}
                >
                  <option value="viewer">viewer</option>
                  <option value="reviewer">reviewer</option>
                  <option value="member">member</option>
                  <option value="admin">admin</option>
                </select>
                <button className="btn-primary" type="submit">
                  Create Invitation
                </button>
              </form>
            </article>

            <article className="card">
              <h2>Secrets References</h2>
              <ul>
                {secrets.map((s) => (
                  <li key={s.id}>
                    <strong>{s.name}</strong> <span className="mono">({s.kind}: {s.ref_target})</span>
                  </li>
                ))}
              </ul>
              <form onSubmit={handleAddSecret} className="form-stack" style={{ marginTop: 16 }}>
                <input
                  className="input"
                  placeholder="Reference name (e.g. OPENAI_KEY)"
                  required
                  value={secName}
                  onChange={(e) => setSecName(e.target.value)}
                />
                <input
                  className="input"
                  placeholder="Env var or vault path"
                  required
                  value={secTarget}
                  onChange={(e) => setSecTarget(e.target.value)}
                />
                <button className="btn-primary" type="submit">
                  Add Secret Reference
                </button>
              </form>
            </article>

            <article className="card">
              <h2>Redacted Audit Log</h2>
              <ul>
                {audit.slice(0, 10).map((a) => (
                  <li key={a.id}>
                    <span className="mono">{a.action}</span> → {a.target_type} ({a.target_id})
                  </li>
                ))}
              </ul>
            </article>
          </section>
        </>
      )}
    </main>
  );
}

