"""Embed KB docs (RETRIEVAL_DOCUMENT) and the 78 unique first messages (RETRIEVAL_QUERY)
with gemini-embedding-001, 768 dims, batched 100 per call.
Per-batch caching in analysis/emb_cache/ so reruns resume where they left off."""
import gzip, json, os, re, time, urllib.request
import numpy as np
import pandas as pd

KEY = os.environ['GEMINI_API_KEY']
URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:batchEmbedContents'
DIM = 768
CACHE = 'analysis/emb_cache'
os.makedirs(CACHE, exist_ok=True)

def embed_batch(texts, task_type):
    body = {'requests': [
        {'model': 'models/gemini-embedding-001',
         'content': {'parts': [{'text': t}]},
         'taskType': task_type,
         'outputDimensionality': DIM} for t in texts]}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    for attempt in range(12):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                out = json.loads(r.read())
            return np.array([e['values'] for e in out['embeddings']], dtype=np.float32)
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503):
                wait = 45 + 20 * attempt
                print(f'  HTTP {e.code}, retry in {wait}s', flush=True); time.sleep(wait)
            else:
                print(e.read().decode()[:500]); raise
        except (urllib.error.URLError, OSError, TimeoutError) as e:
            wait = 30 + 15 * attempt
            print(f'  network error ({e}), retry in {wait}s', flush=True); time.sleep(wait)
    raise RuntimeError('retries exhausted')

def embed_all(texts, task_type, tag, batch=20):
    chunks = []
    for bi, i in enumerate(range(0, len(texts), batch)):
        cache_file = f'{CACHE}/{tag}_{bi:03d}.npy'
        if os.path.exists(cache_file):
            chunks.append(np.load(cache_file))
            print(f'  cache hit {tag} batch {bi}', flush=True)
            continue
        v = embed_batch(texts[i:i+batch], task_type)
        np.save(cache_file, v)
        chunks.append(v)
        print(f'  embedded {min(i+batch,len(texts))}/{len(texts)}', flush=True)
        time.sleep(8)
    v = np.vstack(chunks)
    v = v / np.linalg.norm(v, axis=1, keepdims=True)  # renormalize after truncation
    return v

# ---- parse docs
raw = gzip.open('data/reference_material.json.gz', 'rt', encoding='utf-8').read()
dec = json.JSONDecoder(); docs = []; i = 0
while i < len(raw):
    while i < len(raw) and raw[i] in ' \r\n\t': i += 1
    if i >= len(raw): break
    o, j = dec.raw_decode(raw, i); docs.append(o); i = j
meta = pd.read_csv('analysis/reference_parsed.csv')
assert len(docs) == len(meta) == 1000

print('embedding 1000 KB docs...', flush=True)
doc_vecs = embed_all([d['content'] for d in docs], 'RETRIEVAL_DOCUMENT', 'doc')

q = pd.read_csv('analysis/wp3_queries.csv')
print('embedding 78 queries...', flush=True)
q_vecs = embed_all(q.first_msg.tolist(), 'RETRIEVAL_QUERY', 'query')

np.savez_compressed('analysis/wp3_embeddings.npz', doc_vecs=doc_vecs, q_vecs=q_vecs)
print('saved analysis/wp3_embeddings.npz', doc_vecs.shape, q_vecs.shape)
