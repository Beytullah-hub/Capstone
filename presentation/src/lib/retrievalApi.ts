// Canli retrieval istemcisi. Backend yoksa/yavassa fallback'e duser.
import type { DemoDoc } from '../data/demoCases';

export type RetrieveResponse = {
  category: string;
  topDocs: DemoDoc[];
  live: boolean;
};

export async function checkHealth(): Promise<boolean> {
  try {
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), 2000);
    const r = await fetch('/api/health', { signal: ctrl.signal });
    clearTimeout(t);
    if (!r.ok) return false;
    const j = await r.json();
    return Boolean(j.hasKey);
  } catch {
    return false;
  }
}

export async function retrieve(message: string): Promise<RetrieveResponse | null> {
  try {
    const ctrl = new AbortController();
    const t = setTimeout(() => ctrl.abort(), 8000);
    const r = await fetch('/api/retrieve', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message }),
      signal: ctrl.signal,
    });
    clearTimeout(t);
    if (!r.ok) return null;
    const j = await r.json();
    return { category: j.category, topDocs: j.topDocs, live: true };
  } catch {
    return null;
  }
}
