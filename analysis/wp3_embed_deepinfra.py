"""Embed KB docs + 78 template queries + 117 paraphrases with DeepInfra BAAI/bge-m3 (1024d).
Saves everything to analysis/wp3_embeddings.npz (replaces the aborted Gemini attempt)."""
import gzip, json, os, time, urllib.request
import numpy as np
import pandas as pd

KEY = os.environ['DEEPINFRA_API_KEY']
URL = 'https://api.deepinfra.com/v1/embeddings'

def embed_all(texts, tag, batch=96):
    chunks = []
    for i in range(0, len(texts), batch):
        body = json.dumps({'model': 'BAAI/bge-m3', 'input': texts[i:i+batch]}).encode()
        req = urllib.request.Request(URL, data=body,
            headers={'Content-Type': 'application/json', 'Authorization': f'Bearer {KEY}'})
        for attempt in range(8):
            try:
                with urllib.request.urlopen(req, timeout=180) as r:
                    d = json.loads(r.read())
                chunks.append(np.array([e['embedding'] for e in d['data']], dtype=np.float32))
                break
            except urllib.error.HTTPError as e:
                if e.code in (429, 500, 502, 503):
                    w = 10 * (attempt + 1); print(f'  HTTP {e.code}, retry {w}s', flush=True); time.sleep(w)
                else:
                    print(e.read().decode()[:300]); raise
            except (urllib.error.URLError, OSError):
                time.sleep(15)
        else:
            raise RuntimeError('retries exhausted')
        print(f'  {tag}: {min(i+batch,len(texts))}/{len(texts)}', flush=True)
        time.sleep(1)
    v = np.vstack(chunks)
    return v / np.linalg.norm(v, axis=1, keepdims=True)

raw = gzip.open('data/reference_material.json.gz', 'rt', encoding='utf-8').read()
dec = json.JSONDecoder(); contents = []; i = 0
while i < len(raw):
    while i < len(raw) and raw[i] in ' \r\n\t': i += 1
    if i >= len(raw): break
    o, j = dec.raw_decode(raw, i); contents.append(o['content']); i = j
assert len(contents) == 1000

q = pd.read_csv('analysis/wp3_queries.csv')
para = pd.read_csv('analysis/wp3_paraphrases.csv')

doc_vecs = embed_all(contents, 'docs')
q_vecs = embed_all(q.first_msg.tolist(), 'template-queries')
p_vecs = embed_all(para.paraphrase.tolist(), 'paraphrases')

np.savez_compressed('analysis/wp3_embeddings.npz',
                    doc_vecs=doc_vecs, q_vecs=q_vecs, p_vecs=p_vecs)
print('saved analysis/wp3_embeddings.npz', doc_vecs.shape, q_vecs.shape, p_vecs.shape)
