# WP3 — LLM Triage + Bilgi Bankası Retrieval + Agent Copilot

*Tarih: 2026-07-03 · Kod: `wp3_*.py` · Modeller: DeepInfra `BAAI/bge-m3` (embedding, 1024d), Gemini 2.5 Flash (üretken)*

## 1. Kurulum ve dürüstlük çerçevesi

Şikayet metinleri 78 şablondan ibaret (39 alt kategori × 2 varyant; varyantlardan biri "üçüncü kez arıyorum" öfke versiyonu). Bu yüzden her metrik iki düzlemde raporlanır:
- **Şablon düzlemi:** verinin olduğu hâli — görevler doygun, herkes ~%100 alır.
- **Parafraz düzlemi:** Gemini'ye ürettirilmiş 117 gerçekçi müşteri mesajı (konuşma dili, öfke, yazım hatası — `wp3_paraphrases.csv`) — gerçek dünyanın simülasyonu, yöntemler burada ayrışır.

## 2. Zero-shot triage (Gemini 2.5 Flash)

78 şablon mesaj → 39 alt kategori, 3 toplu istek: **%98,7 doğruluk** (korpus ağırlıklı %97,3). Tek hata anlamsal komşuya: "Kotam doldu..." → `no_data` (doğrusu `data_limit_exceeded`).

**Sunum mesajı:** 78 satırlık bir sözlük tablosu %100 alır; LLM %98,7. Sentetik veride triage "çözülmüş doğar" — biz bunu ölçtük ve bu yüzden triage'ı ürünün merkezi yapmadık. LLM'in gerçek değeri şablon dışı mesajlarda (parafraz üretimi bunu dolaylı gösteriyor).

## 3. Retrieval: bge-m3 embedding vs TF-IDF (`13_retrieval.png`)

Görev: müşteri mesajından 1.000 dokümanlık KB'de doğru çözüm dokümanını bul. Doğruluk ölçütü: dokümanın alt kategorisi = mesajın alt kategorisi (hazır ground truth).

| precision@1 | TF-IDF | bge-m3 |
|---|---|---|
| Şablon sorgular | 1,000 | 0,992 |
| **Gerçekçi parafrazlar** | **0,496** | **0,769** |

- Şablonda ikisi de tavan: kelimeler dokümanla birebir örtüşüyor → "RAG kurduk, precision 1.0" demek anlamsız, görev doygun.
- Gerçekçi dilde TF-IDF yarıya çöküyor; embedding +27 puan önde. Semantik arama yatırımının gerekçesi bu satır.
- bge-m3'ün hataları bile makul: `slow_data`↔`no_internet`, `unexpected_fee`↔`overcharge` gibi insanın da karıştıracağı komşu kategoriler.

## 4. Agent Copilot demosu (`wp3_copilot_demo.txt`)

Uçtan uca zincir, Kasım 2025'ten 3 gerçek şikayetle: müşteri mesajı → top-3 doküman (üçünde de 3/3 doğru alt kategori) → **WP2 churn risk skoru** → riske göre aksiyon önerisi → dokümana dayalı taslak Türkçe yanıt (flash).

| Müşteri | Risk | Copilot önerisi |
|---|---|---|
| #33191 (roaming ücreti) | %33,2 | VIP kanala aktar + jest teklif et |
| #144615 (çağrı düşmesi, 3. arayış) | %12,8 | Çözüm sonrası jest düşün |
| #100767 (tethering) | %0,1 | Standart akış yeterli |

WP2 ile WP3 burada birleşiyor: model kime jest yapılacağını söylüyor, retrieval ajana doğru çözümü getiriyor.

## 5. Kısıtlar ve dürüst gözlemler

- **RAG, KB'si kadar iyidir:** Taslak yanıtlar dokümana sadık ama dokümanların "Çözüm Adımları" 8 jenerik cümleden rastgele seçilmiş gürültü olduğu için yanıtlar da bazen alakasız adım öneriyor (roaming ücreti şikayetine "uygulamayı güncelleyin" gibi). Bu, sistemin değil verinin sınırı — sunumda "gerçek projede ilk yatırım KB kalitesine yapılmalı" mesajı.
- Parafrazlar da LLM üretimi — gerçek müşteri verisi değil; yine de şablon düzleminden çok daha ayırt edici bir test.
- Ücretsiz Gemini embedding kotası (günlük ~1k, toplu istekte içerik başına sayım) pratik değildi; embedding DeepInfra bge-m3'e taşındı (1.195 metin ~1 dk, sorunsuz). Eğitimde kullanılan altyapıyla da uyumlu.

## 6. Çıktılar

- `wp3_embeddings.npz` (1000 doküman + 78 şablon + 117 parafraz, bge-m3 1024d)
- `wp3_retrieval_results.json`, `wp3_triage_results.csv`, `wp3_paraphrases.csv`
- `figs/13_retrieval.png`, `wp3_copilot_demo.txt`
- Kod: `wp3_embed_deepinfra.py`, `wp3_eval2.py`, `wp3_triage.py`, `wp3_paraphrase.py`, `wp3_copilot.py`
