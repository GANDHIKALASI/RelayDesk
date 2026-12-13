import Link from "next/link";

interface DemoSummary {
  workspaces: Array<{ id: string; slug: string; name: string }>;
  bots: Array<{ id: string; name: string; role_summary: string; status: string }>;
  runs: Array<{ id: string; goal: string; status: string }>;
  workers: Array<{ worker_id: string; status: string; last_heartbeat_at: string }>;
}

async function fetchStatus(): Promise<{
  apiStatus: string;
  summary: DemoSummary | null;
}> {
  const apiBase = process.env.API_INTERNAL_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  try {
    const [readyRes, summaryRes] = await Promise.all([
      fetch(`${apiBase}/readyz`, { cache: "no-store" }),
      fetch(`${apiBase}/v1/demo/summary`, { cache: "no-store" }),
    ]);
    const apiStatus = readyRes.ok ? "ready" : `degraded (${readyRes.status})`;
    const summary = summaryRes.ok ? ((await summaryRes.json()) as DemoSummary) : null;
    return { apiStatus, summary };
  } catch {
    return { apiStatus: "offline", summary: null };
  }
}

export default async function HomePage() {
  const { apiStatus, summary } = await fetchStatus();

  return (
    <main className="container">
      <header className="header">
        <span className="wordmark">Relaydesk</span>
        <nav className="nav-links" aria-label="Primary">
          <Link href="/setup">Setup</Link>
          <Link href="/login">Login</Link>
          <Link href="/admin">Admin</Link>
        </nav>
        <span className="badge">
          <span>Sample &amp; Local Stack</span>
          <span className="mono">API: {apiStatus}</span>
        </span>
      </header>

      <section className="hero">
        <h1>
          Local-first AI teammates.
          <br />
          Clear plans, human approval.
        </h1>
        <p>
          Give a bot an outcome, inspect every source and diff, take over the browser when needed,
          and decide what leaves your workspace.
        </p>
        <div className="actions">
          <Link href="/api/health" className="btn-primary">
            Check Web Health
          </Link>
          <a
            href={`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/readyz`}
            className="btn-secondary"
          >
            Inspect API Readiness
          </a>
        </div>
      </section>

      <section className="grid" aria-label="Local workspace status">
        <article className="card">
          <h2>Workspaces (Sample Data)</h2>
          {summary && summary.workspaces.length > 0 ? (
            <ul>
              {summary.workspaces.map((ws) => (
                <li key={ws.id}>
                  <strong>{ws.name}</strong> <span className="mono">({ws.slug})</span>
                </li>
              ))}
            </ul>
          ) : (
            <p>No workspace seeded yet. Run migrations and seed to initialize.</p>
          )}
        </article>

        <article className="card">
          <h2>Teammate Bots (Sample Data)</h2>
          {summary && summary.bots.length > 0 ? (
            <ul>
              {summary.bots.map((bot) => (
                <li key={bot.id}>
                  <strong>{bot.name}</strong> — {bot.role_summary}
                </li>
              ))}
            </ul>
          ) : (
            <p>No bots registered yet.</p>
          )}
        </article>

        <article className="card">
          <h2>Worker Heartbeats</h2>
          {summary && summary.workers.length > 0 ? (
            <ul>
              {summary.workers.map((w) => (
                <li key={w.worker_id}>
                  <span className="mono">{w.worker_id}</span> — {w.status}
                </li>
              ))}
            </ul>
          ) : (
            <p>No active worker heartbeat recorded.</p>
          )}
        </article>
      </section>
    </main>
  );
}

