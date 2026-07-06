"""Final WP3 retrieval evaluation: bge-m3 embeddings (DeepInfra) vs TF-IDF,
on template queries (saturated) and realistic paraphrases (the real test)."""
import gzip, json
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

meta = pd.read_csv('analysis/reference_parsed.csv')
q = pd.read_csv('analysis/wp3_queries.csv')
para = pd.read_csv('analysis/wp3_paraphrases.csv')
emb = np.load('analysis/wp3_embeddings.npz')
doc_vecs, q_vecs, p_vecs = emb['doc_vecs'], emb['q_vecs'], emb['p_vecs']
doc_sub = meta.subcat.values

raw = gzip.open('data/reference_material.json.gz', 'rt', encoding='utf-8').read()
dec = json.JSONDecoder(); contents = []; i = 0
while i < len(raw):
    while i < len(raw) and raw[i] in ' \r\n\t': i += 1
    if i >= len(raw): break
    o, j = dec.raw_decode(raw, i); contents.append(o['content']); i = j

vec = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
D = vec.fit_transform(contents)

def metrics(sim, subs, weights=None):
    order = np.argsort(-sim, axis=1)
    rel = (doc_sub[order] == subs[:, None])
    out = {}
    for k in (1, 3, 5):
        out[f'p@{k}'] = float(np.average(rel[:, :k].mean(axis=1), weights=weights))
    fh = np.argmax(rel, axis=1)
    rr = np.where(rel.any(axis=1), 1.0 / (fh + 1), 0.0)
    out['mrr'] = float(np.average(rr, weights=weights))
    return out

w = q.freq.values / q.freq.sum()
results = {
  'template': {
    'bge_m3': metrics(q_vecs @ doc_vecs.T, q['sub'].values, w),
    'tfidf':  metrics(np.asarray((vec.transform(q.first_msg) @ D.T).todense()), q['sub'].values, w)},
  'paraphrase': {
    'bge_m3': metrics(p_vecs @ doc_vecs.T, para['sub'].values),
    'tfidf':  metrics(np.asarray((vec.transform(para.paraphrase) @ D.T).todense()), para['sub'].values)}}

for qs, d in results.items():
    for m, r in d.items():
        print(f"{qs:11s} {m:7s} " + '  '.join(f'{k}={v:.3f}' for k, v in r.items()))
json.dump(results, open('analysis/wp3_retrieval_results.json', 'w'), indent=1)

# worst paraphrase queries for error inspection
sim = p_vecs @ doc_vecs.T
order = np.argsort(-sim, axis=1)
rel5 = (doc_sub[order[:, :5]] == para['sub'].values[:, None]).mean(axis=1)
print('\nworst paraphrases (bge-m3):')
for wi in np.argsort(rel5)[:6]:
    print(f"  p@5={rel5[wi]:.1f} true={para['sub'][wi]:22s} top1={meta.iloc[order[wi,0]].subcat:22s} msg={para.paraphrase[wi][:70]}")
print('saved analysis/wp3_retrieval_results.json')
