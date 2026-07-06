# Bundlekom Capstone — Keşif Bulguları ve Yol Haritası

*Tarih: 2026-07-03 · Veri: Oca 2023 – Ara 2025, 200.000 müşteri*

## 0. Veri Envanteri

| Dosya | Kayıt | İçerik |
|---|---|---|
| customer.json | 200.000 | customer_id, city (8 şehir), birth_year (1944–2005) |
| customer_spending.json | 4.323.254 | müşteri-ay bazında bill_amount + data_usage |
| customer_complaints.json | 2.163.345 | 10 kategori / 39 alt kategori + tam Türkçe chat transkripti |
| reference_material.json | 1.000 | Markdown destek makalesi (Türkçe) |

Veri kalitesi: null yok, duplike yok, FK kırığı yok, hayalet kayıt yok. Veri sentetik ve **bilinçli yerleştirilmiş sinyaller + bilinçli tuzaklar** içeriyor.

## 1. Ana Bulgular (sinyaller)

1. **Churn problemi devasa:** Herkes Oca 2023'te başlıyor (yeni müşteri edinimi yok), 36 ay sonunda müşterilerin **%61'i (122.498 kişi) gitmiş**. Aktif taban 200.000 → 77.502'ye düşmüş. Giden müşterilerin son fatura toplamı ~5,87M birim/ay kayıp gelir demek.
2. **Şikayet → churn, doz-yanıt ilişkili:** Ayda şikayet yoksa ertesi ay ayrılma olasılığı **%1,7**; 1 şikayet → %6,1; 2 → %10,6; 3 → %15; 7 → %32,7. Churn edenlerin %69'unun son aktif ayında şikayeti var.
3. **Kategori önem sırası:** roaming (%18,0), coverage (%17,2), billing (%16,2) ayrılma tetikleyicisi; diğer 7 kategori ~%8,2'de kümeleniyor. Billing hacimce de en büyük (583k şikayet).
4. **Retention jestleri işe yarıyor (görünüşte):** Kapanış mesajları 3 katman — standart / sadakat jesti (indirim, ek hak) / VIP. Jest alan ayların ertesi-ay ayrılması: T1 %10,2 → T2 %9,2 → T3 (VIP) %8,0. (Seçilim yanlılığı tartışılmalı — kime jest yapıldığı rastgele değil olabilir.)
5. **Fiyatlama:** Fatura kullanıma bağlı DEĞİL (müşteri-içi corr ≈ 0; müşteriler-arası 0,61 → sabit plan seviyeleri). Her Ocak'ta zam adımı: 47,3 → 52,9 → 56,8.
6. **Ara boşluklar (eksik aylar):** 42.574 müşteride 1–34 aylık iç boşluk var — gidip **geri dönenler**. Churn tanımı bu yüzden dikkat ister: "bir ay yok" ≠ churn; kesin churn = bir daha dönmemek. Bu, rehberdeki "think about the reason" sorusunun cevabı.

## 2. Tuzaklar (kafa karıştırıcılar) — sunumda ayrı slayt değeri var

| Tuzak | Kanıt |
|---|---|
| **city** — hiçbir şeyi açıklamıyor | churn %61,0–61,9 (fark yok), avg fatura 51,6–52,4, şikayet karışımı şehirler arası aynı |
| **birth_year** — neredeyse ilgisiz | churn ve fatura ile corr ≈ 0; sadece data_usage ile hafif (-0,15, yaşlılar daha çok kullanıyor — tersine mantık, muhtemelen bilinçli tuzak) |
| **Fatura anomalisi → billing şikayeti** hipotezi boş | şikayet olan aylarda fatura/ortalama oranı 1,002 vs 1,000 — rehberdeki "anomaly detection" fikri çıkmaz sokak |
| **KB "Çözüm Adımları" gürültü** | 1.000 dokümandaki 4.013 adım sadece **8 benzersiz jenerik cümleden** rastgele seçilmiş; 1.000 doküman = 39 benzersiz makalenin ~25'er kopyası |
| **Şikayet metni sınıflandırma "başarısı"** | 2,16M şikayetin ilk mesajı sadece **78 şablon** (alt kategori başına 2) — herhangi bir model ~%100 alır; teknik olarak cezbedici, business olarak değersiz |

## 3. Seçilen Problem Çerçevesi

> **"Bundlekom müşteri kanaması yaşıyor. Kim, ne zaman, neden gidiyor — ve kimi, hangi aksiyonla tutabiliriz?"**

İş değeri zinciri: erken uyarı skoru → riskli müşteriye hedefli jest → kurtarılan aylık gelir. Model çıktısı doğrudan aksiyona (jest/VIP kanalı) bağlanıyor; jestlerin etkisi veride ölçülebilir olduğu için basit bir ROI hesabı kurulabilir.

### İş paketleri

**WP1 — Churn tanımı + EDA (temel)**
- Churn'ü tanımla (öneri: son ay < 202512 VE geri dönüş yok; gap'lere ayrı "askıya alma / geri kazanılan" segmenti).
- Kohort/hayatta kalma eğrisi, kayıp gelir hesabı, kategori-bazlı churn sürücüleri, tuzak feature kanıtları.

**WP2 — Churn erken uyarı modeli (klasik ML, açıklanabilir)**
- Birim: müşteri-ay. Hedef: önümüzdeki ay ayrılma.
- Feature'lar: son 1/3/6 ay şikayet sayısı + kategori kırılımı (özellikle roaming/coverage/billing), tenure, jest/VIP geçmişi, fatura seviyesi. city/birth_year bilinçli olarak dışarıda (kanıtıyla).
- Zaman-bazlı split (ör. eğitim ≤202506, test 202507+). Baseline: lojistik regresyon → sonra GBM. Metrik: PR-AUC + iş metriği ("top-%10 risk dilimini ara → kurtarılan gelir").

**WP3 — LLM/RAG katmanı: Agent Copilot + Triage (bootcamp'in AI beklentisi)**
- Türkçe ilk mesaj → kategori/alt kategori (LLM zero-shot vs. basit baseline; şablon gerçeğini dürüstçe raporla).
- Alt kategori → doğru KB dokümanı getirme (embedding retrieval, precision@k ölçümü — etiketler hazır ground truth).
- Copilot cevabı + müşterinin churn risk skorunu ekrana getirme = WP2 ile WP3'ün birleştiği nokta ("riskli müşteri şikayet ederken ajan jest yetkisini görsün").

**WP4 — Sunum (en son)**
- Kurgu: problem keşfi → tuzaklardan kaçınma → churn hikâyesi → model → copilot demo → ROI.
- "Yapmadıklarımız ve neden" slaytı (anomaly detection, metin sınıflandırma, city/age segmentasyonu) jüri için güçlü farklılaştırıcı.

### Sıra ve bağımlılık
WP1 → WP2 → WP3 (WP2'nin skoru WP3 demosuna girer) → WP4.

## 4. Teknik Altyapı
- `analysis/bundlekom.duckdb`: customer, spending, complaints (chat özeti + ilk/son mesaj), ref_docs tabloları hazır.
- Ham chat transkriptleri gerektiğinde `data/customer_complaints.json.gz`'den stream edilir.
- Not: LFS objeleri upstream'den çekildi; `data/*.gz` artık gerçek dosyalar (~170 MB toplam).
