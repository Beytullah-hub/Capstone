"""Agent Copilot demo: live complaint -> KB retrieval + churn risk + gesture advice + drafted reply.
Uses cached embeddings (no embed calls); 3 flash calls for reply drafting."""
import gzip, json, os, time, urllib.request
import numpy as np
import pandas as pd
import duckdb

KEY = os.environ['GEMINI_API_KEY']
GEN = 'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent'

meta = pd.read_csv('analysis/reference_parsed.csv')
q = pd.read_csv('analysis/wp3_queries.csv')
emb = np.load('analysis/wp3_embeddings.npz')
doc_vecs, q_vecs = emb['doc_vecs'], emb['q_vecs']
scores = pd.read_parquet('analysis/wp2_test_scores.parquet')
latest = scores[scores.m == scores.m.max()].set_index('customer_id')

# doc contents for grounding
raw = gzip.open('data/reference_material.json.gz', 'rt', encoding='utf-8').read()
dec = json.JSONDecoder(); contents = []; i = 0
while i < len(raw):
    while i < len(raw) and raw[i] in ' \r\n\t': i += 1
    if i >= len(raw): break
    o, j = dec.raw_decode(raw, i); contents.append(o['content']); i = j

con = duckdb.connect('analysis/bundlekom.duckdb')
# 3 demo cases from Nov 2025: high / medium / low churn risk, different categories
demo = con.execute("""
SELECT c.customer_id, c.first_msg, c.problem_category, c.problem_subcategory
FROM complaints c WHERE c.billing_year_month = '202511'
QUALIFY row_number() OVER (PARTITION BY c.problem_category ORDER BY random()) = 1
LIMIT 30""").df()
demo = demo[demo.customer_id.isin(latest.index)]
demo['risk'] = demo.customer_id.map(latest.score)
demo = pd.concat([demo.nlargest(1, 'risk'), demo.iloc[[len(demo)//2]], demo.nsmallest(1, 'risk')])

def draft_reply(msg, doc_text):
    prompt = f"""Sen bir telekom musteri hizmetleri temsilcisisin. Musteri mesaji:
"{msg}"

Ilgili resmi cozum dokumani:
{doc_text}

Bu dokumana dayanarak musteriye kibar, kisa (3-4 cumle) Turkce bir yanit tasla.
Sadece dokumandaki adimlara atifta bulun, uydurma."""
    body = {'contents': [{'parts': [{'text': prompt}]}],
            'generationConfig': {'temperature': 0.3}}
    req = urllib.request.Request(GEN, data=json.dumps(body).encode(),
                                 headers={'Content-Type': 'application/json', 'x-goog-api-key': KEY})
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                out = json.loads(r.read())
            return out['candidates'][0]['content']['parts'][0]['text'].strip()
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 503):
                time.sleep(20 * (attempt + 1))
            else:
                raise
    return '<yanit uretilemedi>'

msg_to_qi = {m: i for i, m in enumerate(q.first_msg)}
lines = []
for _, row in demo.iterrows():
    qi = msg_to_qi[row.first_msg]
    sim = q_vecs[qi] @ doc_vecs.T
    top3 = np.argsort(-sim)[:3]
    risk = row.risk
    gesture = ('VIP kanalina aktar + jest teklif et' if risk > 0.15 else
               'cozum sonrasi jest dusun' if risk > 0.07 else 'standart akis yeterli')
    reply = draft_reply(row.first_msg, contents[top3[0]])
    block = f"""
{'='*76}
AGENT COPILOT  |  musteri #{int(row.customer_id)}  |  Kasim 2025
{'='*76}
MUSTERI MESAJI : {row.first_msg}
GERCEK ETIKET  : {row.problem_category} / {row.problem_subcategory}

CHURN RISKI    : {risk:.1%}  ->  ONERI: {gesture}

GETIRILEN DOKUMANLAR (top-3):
""" + '\n'.join(f'  {r+1}. {meta.iloc[d].document_id}  [{meta.iloc[d].subcat}]  "{meta.iloc[d].title}"'
                for r, d in enumerate(top3)) + f"""

TASLAK YANIT (gemini-2.5-flash, dokumana dayali):
{reply}
"""
    lines.append(block)
    print(block, flush=True)
    time.sleep(8)

open('analysis/wp3_copilot_demo.txt', 'w', encoding='utf-8').write('\n'.join(lines))
print('saved analysis/wp3_copilot_demo.txt')
