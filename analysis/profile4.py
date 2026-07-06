import gzip, json, re
from collections import Counter

raw = gzip.open('data/reference_material.json.gz','rt',encoding='utf-8').read()
# concatenated pretty-printed JSON objects -> split
docs = []
dec = json.JSONDecoder()
i = 0
while i < len(raw):
    while i < len(raw) and raw[i] in ' \r\n\t': i += 1
    if i >= len(raw): break
    obj, j = dec.raw_decode(raw, i)
    docs.append(obj); i = j

print('n_docs:', len(docs))
print('keys union:', Counter(k for d in docs for k in d))

no_id = [d for d in docs if not d.get('document_id')]
print('docs without document_id:', len(no_id))

cats = Counter()
subs = Counter()
missing_cat, missing_notlar = 0, 0
for d in docs:
    c = d['content']
    m = re.search(r'\*\*Kategori:\*\*\s*(.+)', c)
    cats[m.group(1).strip() if m else '<NONE>'] += 1
    if not m: missing_cat += 1
    m2 = re.search(r"'([a-z_]+)' sorununun", c)
    subs[m2.group(1) if m2 else '<NONE>'] += 1
    if not m2: missing_notlar += 1

print('kategori dist:', dict(cats))
print('missing kategori:', missing_cat, '| missing subcat note:', missing_notlar)
print('n distinct subcats in docs:', len([s for s in subs if s != '<NONE>']))
print('subcat dist top 20:', subs.most_common(20))

# any docs with empty/short content
short = [d['document_id'] for d in docs if len(d.get('content') or '') < 50]
print('short/empty content docs:', short[:20], 'count:', len(short))

# check sections presence
sec_missing = Counter()
for d in docs:
    c = d['content']
    for sec in ['# ', '## Sorun', '## Cozum Adimlari', '## Notlar', '**Kategori:**']:
        if sec not in c: sec_missing[sec] += 1
print('section missing counts:', dict(sec_missing))

# save parsed docs for later
import csv
with open('analysis/reference_parsed.csv','w',newline='',encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['document_id','title','kategori','subcat','content_len'])
    for d in docs:
        c = d['content']
        t = re.search(r'^#\s*(.+)', c, re.M)
        m = re.search(r'\*\*Kategori:\*\*\s*(.+)', c)
        m2 = re.search(r"'([a-z_]+)' sorununun", c)
        w.writerow([d.get('document_id'), t.group(1).strip() if t else '', m.group(1).strip() if m else '', m2.group(1) if m2 else '', len(c)])
print('saved analysis/reference_parsed.csv')
