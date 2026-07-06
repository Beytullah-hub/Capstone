"""Retrieval evaluation: Gemini embeddings vs TF-IDF baseline.
Relevance: doc is relevant to a query iff doc.subcat == query subcategory.
Metrics weighted by real message frequency in the 2.16M complaint corpus."""
import json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

meta = pd.read_csv('analysis/reference_parsed.csv')
q = pd.read_csv('analysis/wp3_queries.csv')
emb = np.load('analysis/wp3_embeddings.npz')
doc_vecs, q_vecs = emb['doc_vecs'], emb['q_vecs']

doc_sub = meta.subcat.values
weights = q.freq.values / q.freq.sum()

def evaluate(sim, name):
    res = {}
    order = np.argsort(-sim, axis=1)
    rel = (doc_sub[order] == q['sub'].values[:, None])
    for k in (1, 3, 5):
        p_at_k = rel[:, :k].mean(axis=1)
        res[f'p@{k}'] = float(np.average(p_at_k, weights=weights))
    first_hit = np.argmax(rel, axis=1)
    rr = np.where(rel.any(axis=1), 1.0 / (first_hit + 1), 0.0)
    res['mrr'] = float(np.average(rr, weights=weights))
    print(f"{name:22s} " + '  '.join(f'{k}={v:.3f}' for k, v in res.items()))
    return res

results = {}
# ---- Gemini embeddings
results['gemini_embedding'] = evaluate(q_vecs @ doc_vecs.T, 'gemini-embedding-001')

# ---- TF-IDF baseline (word 1-2 grams, on raw ascii-ish Turkish)
import gzip
raw = gzip.open('data/reference_material.json.gz', 'rt', encoding='utf-8').read()
dec = json.JSONDecoder(); contents = []; i = 0
while i < len(raw):
    while i < len(raw) and raw[i] in ' \r\n\t': i += 1
    if i >= len(raw): break
    o, j = dec.raw_decode(raw, i); contents.append(o['content']); i = j
vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
D = vec.fit_transform(contents)
Q = vec.transform(q.first_msg.tolist())
results['tfidf'] = evaluate(np.asarray((Q @ D.T).todense()), 'tfidf-word12')

json.dump(results, open('analysis/wp3_retrieval_results.json', 'w'), indent=1)
print('saved analysis/wp3_retrieval_results.json')

# ---- error inspection: worst queries for gemini
sim = q_vecs @ doc_vecs.T
order = np.argsort(-sim, axis=1)
print('\nworst queries (gemini, p@5):')
rel5 = (doc_sub[order[:, :5]] == q['sub'].values[:, None]).mean(axis=1)
worst = np.argsort(rel5)[:8]
for w in worst:
    top1 = meta.iloc[order[w, 0]]
    print(f"  p@5={rel5[w]:.1f} true={q['sub'][w]:22s} top1={top1.subcat:22s} msg={q.first_msg[w][:70]}")
