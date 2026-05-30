import { useEffect, useState } from 'react';

// Recent-chats list for the shared sidebar (home page only). Lives in the
// AppSidebar slot as its own island so the sidebar itself stays a static
// Astro component. Selecting a chat is a plain navigation to /c/<id> — the
// chat app loads the session from the path on mount — so there's no
// cross-island state to coordinate.

type SessionSummary = { id: string; title: string; updated_at: string };

function relativeTime(sqlUtc: string): string {
  const t = Date.parse(sqlUtc.replace(' ', 'T') + 'Z');
  if (Number.isNaN(t)) return '';
  const mins = Math.round((Date.now() - t) / 60000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  const hrs = Math.round(mins / 60);
  if (hrs < 24) return `${hrs}h ago`;
  const days = Math.round(hrs / 24);
  if (days < 30) return `${days}d ago`;
  return new Date(t).toLocaleDateString();
}

export function RecentChats() {
  const [sessions, setSessions] = useState<SessionSummary[]>([]);
  const [curId, setCurId] = useState<string | null>(null);

  useEffect(() => {
    const m = window.location.pathname.match(/^\/c\/([^/]+)/);
    setCurId(m ? decodeURIComponent(m[1]) : null);
    let alive = true;
    fetch('/api/sessions', { headers: { accept: 'application/json' } })
      .then((r) => (r.ok ? r.json() : null))
      .then((raw) => {
        const d = raw as { sessions?: SessionSummary[] } | null;
        if (alive && d?.sessions) setSessions(d.sessions);
      })
      .catch(() => {});
    return () => {
      alive = false;
    };
  }, []);

  return (
    <div className="recent-chats">
      <div className="app-sidebar__label">Recent chats</div>
      {sessions.length === 0 ? (
        <p className="recent-chats__empty">Your chats show up here so you can pick up where you left off.</p>
      ) : (
        <ul>
          {sessions.map((s) => (
            <li key={s.id}>
              <a href={`/c/${s.id}`} className={s.id === curId ? 'active' : ''} title={s.title}>
                <span className="recent-chats__title">{s.title || 'Untitled chat'}</span>
                <span className="recent-chats__time">{relativeTime(s.updated_at)}</span>
              </a>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
