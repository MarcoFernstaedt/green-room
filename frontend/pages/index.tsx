import { useState, useRef, FormEvent } from 'react';

interface BriefingResponse {
  id: string;
  person_name: string;
  company_name: string;
  briefing_text: string;
  audio_url: string | null;
  sources: string | null;
  cached: boolean;
}

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export default function Home() {
  const [person, setPerson] = useState('');
  const [company, setCompany] = useState('');
  const [role, setRole] = useState('');
  const [loading, setLoading] = useState(false);
  const [briefing, setBriefing] = useState<BriefingResponse | null>(null);
  const [error, setError] = useState('');
  const audioRef = useRef<HTMLAudioElement>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!person.trim() || !company.trim()) return;

    setLoading(true);
    setError('');
    setBriefing(null);

    try {
      const res = await fetch(`${API_BASE}/briefing`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          person_name: person,
          company_name: company,
          role_hint: role || undefined,
        }),
      });

      if (!res.ok) {
        const data = await res.json().catch(() => ({}));
        throw new Error(data.detail || `HTTP ${res.status}`);
      }

      const data: BriefingResponse = await res.json();
      setBriefing(data);
    } catch (err: any) {
      setError(err.message || 'Request failed');
    } finally {
      setLoading(false);
    }
  }

  return (
    <div style={{ maxWidth: 640, margin: '0 auto', padding: '2rem 1rem', fontFamily: 'system-ui, sans-serif' }}>
      <header style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2rem', margin: 0 }}>The Green Room</h1>
        <p style={{ color: '#666', marginTop: '0.5rem' }}>
          Your personal pre-game show. Enter who you are meeting and walk in prepared.
        </p>
      </header>

      <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1rem', marginBottom: '2rem' }}>
        <div>
          <label htmlFor="person" style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>
            Person Name
          </label>
          <input
            id="person"
            type="text"
            value={person}
            onChange={(e) => setPerson(e.target.value)}
            placeholder="e.g. Sarah Chen"
            required
            style={{ width: '100%', padding: '0.75rem', fontSize: '1rem', borderRadius: 6, border: '1px solid #ccc' }}
          />
        </div>

        <div>
          <label htmlFor="company" style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>
            Company Name
          </label>
          <input
            id="company"
            type="text"
            value={company}
            onChange={(e) => setCompany(e.target.value)}
            placeholder="e.g. Stripe"
            required
            style={{ width: '100%', padding: '0.75rem', fontSize: '1rem', borderRadius: 6, border: '1px solid #ccc' }}
          />
        </div>

        <div>
          <label htmlFor="role" style={{ display: 'block', fontWeight: 600, marginBottom: '0.25rem' }}>
            Role Hint (optional)
          </label>
          <input
            id="role"
            type="text"
            value={role}
            onChange={(e) => setRole(e.target.value)}
            placeholder="e.g. VP Engineering"
            style={{ width: '100%', padding: '0.75rem', fontSize: '1rem', borderRadius: 6, border: '1px solid #ccc' }}
          />
        </div>

        <button
          type="submit"
          disabled={loading}
          style={{
            padding: '0.875rem',
            fontSize: '1rem',
            fontWeight: 600,
            color: '#fff',
            background: loading ? '#999' : '#111',
            border: 'none',
            borderRadius: 6,
            cursor: loading ? 'not-allowed' : 'pointer',
          }}
        >
          {loading ? 'Preparing your briefing...' : 'Generate Briefing'}
        </button>
      </form>

      {error && (
        <div style={{ padding: '1rem', background: '#fee', color: '#c00', borderRadius: 6, marginBottom: '1rem' }}>
          {error}
        </div>
      )}

      {briefing && (
        <article style={{ border: '1px solid #ddd', borderRadius: 8, padding: '1.5rem', background: '#fafafa' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
            <h2 style={{ margin: 0, fontSize: '1.25rem' }}>
              {briefing.person_name} @ {briefing.company_name}
            </h2>
            {briefing.cached && (
              <span style={{ fontSize: '0.75rem', color: '#666', background: '#eee', padding: '0.25rem 0.5rem', borderRadius: 4 }}>
                cached
              </span>
            )}
          </div>

          {briefing.audio_url && (
            <div style={{ marginBottom: '1rem' }}>
              <audio ref={audioRef} controls src={`${API_BASE}${briefing.audio_url}`} style={{ width: '100%' }} />
            </div>
          )}

          <div style={{ lineHeight: 1.6, whiteSpace: 'pre-wrap' }}>
            {briefing.briefing_text}
          </div>

          {briefing.sources && (
            <details style={{ marginTop: '1.5rem' }}>
              <summary style={{ cursor: 'pointer', fontWeight: 600, color: '#555' }}>Sources</summary>
              <pre style={{ whiteSpace: 'pre-wrap', fontSize: '0.875rem', color: '#555', marginTop: '0.5rem' }}>
                {briefing.sources}
              </pre>
            </details>
          )}
        </article>
      )}

      <footer style={{ marginTop: '3rem', textAlign: 'center', color: '#999', fontSize: '0.875rem' }}>
        The Green Room — built by Imperator
      </footer>
    </div>
  );
}
