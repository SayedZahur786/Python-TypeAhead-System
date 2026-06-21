export interface Suggestion {
  query: string;
  score: number;
}

const API_BASE = import.meta.env.VITE_API_URL || '';

export async function fetchSuggestions(query: string): Promise<Suggestion[]> {
  const resp = await fetch(`${API_BASE}/suggest?q=${encodeURIComponent(query)}`);
  if (!resp.ok) throw new Error(`Failed to fetch suggestions: ${resp.status}`);
  return resp.json();
}

export async function submitSearch(query: string): Promise<void> {
  const resp = await fetch(`${API_BASE}/search`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ query }),
  });
  if (!resp.ok) throw new Error(`Failed to submit search: ${resp.status}`);
}

export async function fetchTrending(): Promise<Suggestion[]> {
  const resp = await fetch(`${API_BASE}/trending`);
  if (!resp.ok) throw new Error(`Failed to fetch trending: ${resp.status}`);
  return resp.json();
}
