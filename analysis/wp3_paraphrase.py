"""Generate realistic paraphrases of the 39 subcategory complaint messages with flash.
These simulate real-world (non-template) customer language for a robust retrieval test."""
import json, os, time, urllib.request
import pandas as pd

KEY = os.environ['GEMINI_API_KEY']
URL = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent'

q = pd.read_csv('analysis/wp3_queries.csv')
# one representative (non-"ucuncu kez") message per subcategory
base = q[~q.first_msg.str.startswith('Bu konuda')].drop_duplicates('sub')
assert len(base) == 39

def call(prompt):
    body = {'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {'temperature': 0.9, 'responseMimeType': 'application/json'}}
    req = urllib.request.Request(URL, data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    for attempt in range(8):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                out = json.loads(r.read())
            return json.loads(out['candidates'][0]['content']['parts'][0]['text'])
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503):
                w = 20 * (attempt + 1); print(f'  HTTP {e.code}, retry {w}s', flush=True); time.sleep(w)
            else:
                print(e.read().decode()[:300]); raise
        except (urllib.error.URLError, OSError) as e:
            time.sleep(20)
    raise RuntimeError('retries exhausted')

rows = []
B = 13
items = list(base[['sub', 'first_msg']].itertuples(index=False))
for i in range(0, len(items), B):
    chunk = items[i:i+B]
    listing = '\n'.join(f'{j}. [{s}] "{m}"' for j, (s, m) in enumerate(chunk))
    prompt = f"""Asagida bir telekom operatorune gelen sablon musteri sikayetleri var.
Her biri icin, AYNI sorunu yasayan GERCEK bir musterinin yazabilecegi 3 farkli mesaj uret.
Kurallar: gunluk konusma dili, farkli kelimeler kullan (sablondaki kelimeleri tekrarlama),
kimi kisa ve ofkeli, kimi uzun ve detayli olsun, yazim hatasi serbest. Turkce yaz.

{listing}

SADECE su formatta JSON dondur: {{"0": ["mesaj1","mesaj2","mesaj3"], "1": [...], ...}}"""
    out = call(prompt)
    for j, (s, m) in enumerate(chunk):
        for p in out[str(j)]:
            rows.append({'sub': s, 'paraphrase': p})
    print(f'paraphrased {min(i+B,len(items))}/39', flush=True)
    time.sleep(10)

pd.DataFrame(rows).to_csv('analysis/wp3_paraphrases.csv', index=False)
print(f'saved {len(rows)} paraphrases -> analysis/wp3_paraphrases.csv')
