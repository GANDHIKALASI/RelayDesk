"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export default function SetupPage() {
  const router = useRouter();
  const [initialized, setInitialized] = useState<boolean | null>(null);
  const [email, setEmail] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [password, setPassword] = useState("");
  const [workspaceName, setWorkspaceName] = useState("Local Team");
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    fetch(`${API}/v1/setup/status`)
      .then((r) => r.json())
      .then((d) => setInitialized(Boolean(d.initialized)))
      .catch(() => setInitialized(false));
  }, []);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      const res = await fetch(`${API}/v1/setup`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({
          email,
          display_name: displayName,
          password,
          workspace_name: workspaceName,
        }),
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data.detail || "Setup failed");
        return;
      }
      if (data.token) {
        localStorage.setItem("relaydesk_token", data.token);
      }
      router.push("/admin");
    } catch {
      setError("Could not reach API server");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="container">
      <header className="header">
        <Link href="/" className="wordmark">
          Relaydesk
        </Link>
        <nav className="nav-links">
          <Link href="/login">Login</Link>
          <Link href="/admin">Admin</Link>
        </nav>
      </header>

      <section className="hero">
        <h1>Local setup wizard</h1>
        <p>Create the initial workspace owner and local workspace.</p>
      </section>

      {initialized ? (
        <div className="notice">
          This instance is already initialized. <Link href="/login">Sign in</Link> or open{" "}
          <Link href="/admin">Admin</Link>.
        </div>
      ) : (
        <form onSubmit={handleSubmit} className="form-stack">
          {error && <div className="notice">{error}</div>}
          <label className="field">
            Workspace name
            <input
              className="input"
              required
              value={workspaceName}
              onChange={(e) => setWorkspaceName(e.target.value)}
            />
          </label>
          <label className="field">
            Your name
            <input
              className="input"
              required
              value={displayName}
              onChange={(e) => setDisplayName(e.target.value)}
            />
          </label>
          <label className="field">
            Email
            <input
              className="input"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label className="field">
            Password (min 8 characters)
            <input
              className="input"
              type="password"
              minLength={8}
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <button className="btn-primary" type="submit" disabled={submitting}>
            {submitting ? "Initializing..." : "Initialize Relaydesk"}
          </button>
        </form>
      )}
    </main>
  );
}

