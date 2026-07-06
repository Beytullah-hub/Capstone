"""Zero-shot triage: gemini-2.5-flash classifies the 78 unique first messages
into 39 subcategories. Corpus accuracy = frequency-weighted accuracy.
Batched 26 messages per request -> 3 requests total."""
import json, os, time, urllib.request
import pandas as pd

KEY = os.environ['GEMINI_API_KEY']
URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent'

q = pd.read_csv('analysis/wp3_queries.csv')
meta = pd.read_csv('analysis/reference_parsed.csv')
subcats = sorted(meta.subcat.unique())
assert len(subcats) == 39

def call_flash(messages, start_id):
    numbered = '\n'.join(f'{start_id+i}. {m}' for i, m in enumerate(messages))
    prompt = f"""Asagida bir telekom operatorunun musteri sikayet mesajlari var (Turkce).
Her mesaji su 39 alt kategoriden birine ata: {', '.join(subcats)}

Mesajlar:
{numbered}

SADECE su formatta bir JSON dondur, baska hicbir sey yazma:
{{"<mesaj_no>": "<alt_kategori>", ...}}"""
    body = {'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {'temperature': 0, 'responseMimeType': 'application/json'}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.loads(r.read())
            return json.loads(out['candidates'][0]['content']['parts'][0]['text'])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503):
                wait = 20 * (attempt + 1)
                print(f'  HTTP {e.code}, retry in {wait}s'); time.sleep(wait)
            else:
                print(e.read().decode()[:500]); raise
    raise RuntimeError('retries exhausted')

preds = {}
B = 26
for i in range(0, len(q), B):
    batch = q.first_msg.iloc[i:i+B].tolist()
    preds.update(call_flash(batch, i))
    print(f'classified {min(i+B,len(q))}/{len(q)}')
    time.sleep(8)

q['pred'] = [preds.get(str(i), '<missing>') for i in range(len(q))]
q['correct'] = q.pred == q['sub']
unweighted = q.correct.mean()
weighted = (q.correct * q.freq).sum() / q.freq.sum()
print(f'unweighted accuracy (78 msgs): {unweighted:.3f}')
print(f'corpus-weighted accuracy (2.16M complaints): {weighted:.3f}')
print('\nerrors:')
for _, r in q[~q.correct].iterrows():
    print(f"  true={r['sub']:22s} pred={r.pred:22s} freq={r.freq:7d} msg={r.first_msg[:60]}")

q[['first_msg', 'sub', 'pred', 'correct', 'freq']].to_csv('analysis/wp3_triage_results.csv', index=False)
json.dump({'unweighted': unweighted, 'weighted': weighted},
          open('analysis/wp3_triage_summary.json', 'w'))
print('saved analysis/wp3_triage_results.csv')
