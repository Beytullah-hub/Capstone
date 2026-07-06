// Kucuk demo backend: mesaji bge-m3 ile embed eder, yerel dokuman vektorleriyle
// kosinus benzerligi hesaplar, top-3 dokumani doner.
// API anahtari yalnizca burada okunur — tarayici bundle'ina asla girmez.
import express from 'express';
import { readFileSync } from 'fs';
import { fileURLToPath } from 'url';
import { dirname, join } from 'path';
import dotenv from 'dotenv';

const here = dirname(fileURLToPath(import.meta.url));
dotenv.config({ path: join(here, '..', '.env.local') });

const KEY = process.env.DEEPINFRA_API_KEY || '';
const DIM = 1024;

const meta = JSON.parse(readFileSync(join(here, 'data', 'docs_meta.json'), 'utf-8'));
const raw = readFileSync(join(here, 'data', 'doc_vecs.f32'));
const docVecs = new Float32Array(raw.buffer, raw.byteOffset, raw.byteLength / 4);
console.log(`[server] ${meta.length} dokuman, ${docVecs.length / DIM} vektor yuklendi. API key: ${KEY ? 'var' : 'YOK (fallback modu)'}`);

const catMap = {
  Faturalandirma: 'billing', 'Kapsama Alani': 'coverage', 'Yurtdisi Kullanim': 'roaming',
  'Mobil Internet': 'data', Hiz: 'speed', 'Sesli Arama': 'voice', Baglanti: 'connectivity',
  'SIM ve Cihaz': 'sim_device', Donanim: 'equipment', Kurulum: 'installation',
};

async function embed(text) {
  const r = await fetch('https://api.deepinfra.com/v1/embeddings', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${KEY}` },
    body: JSON.stringify({ model: 'BAAI/bge-m3', input: [text] }),
  });
  if (!r.ok) throw new Error(`embed HTTP ${r.status}`);
  const j = await r.json();
  const v = Float32Array.from(j.data[0].embedding);
  let n = 0;
  for (const x of v) n += x * x;
  n = Math.sqrt(n);
  for (let i = 0; i < v.length; i++) v[i] /= n;
  return v;
}

const app = express();
app.use(express.json());

app.get('/api/health', (_req, res) => res.json({ ok: true, hasKey: Boolean(KEY) }));

app.post('/api/retrieve', async (req, res) => {
  try {
    const message = String(req.body?.message || '').slice(0, 500);
    if (!message || !KEY) return res.status(400).json({ error: 'no message or key' });
    const q = await embed(message);
    const scores = new Array(meta.length);
    for (let d = 0; d < meta.length; d++) {
      let s = 0;
      const off = d * DIM;
      for (let k = 0; k < DIM; k++) s += q[k] * docVecs[off + k];
      scores[d] = [s, d];
    }
    scores.sort((a, b) => b[0] - a[0]);
    const top = scores.slice(0, 3).map(([s, d]) => ({
      document_id: meta[d].document_id,
      title: meta[d].title,
      score: Number(s.toFixed(3)),
      excerpt: meta[d].excerpt,
    }));
    const best = meta[scores[0][1]];
    res.json({
      category: `${catMap[best.kategori] || best.kategori} / ${best.subcat}`,
      topDocs: top,
    });
  } catch (e) {
    console.error('[retrieve]', e.message);
    res.status(502).json({ error: 'retrieval failed' });
  }
});

app.listen(5175, () => console.log('[server] http://localhost:5175'));
