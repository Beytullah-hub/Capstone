# WP1 — Churn Tanımı ve Keşifsel Analiz (EDA)

*Tarih: 2026-07-03 · Girdi: `analysis/bundlekom.duckdb` · Görseller: `analysis/figs/`*

## 1. Churn tanımı (resmî, WP2'de de bu kullanılacak)

Veride "iptal etti" bayrağı yok; yokluk üzerinden tanımlıyoruz. İki farklı olay var ve karıştırılmamalı:

- **Kesin churn:** Müşterinin son faturalı ayı < 202512 → bir daha hiç dönmemiş. (Veri 202512'de bittiği için o ayda aktif olanlar "hayatta/sansürlü" sayılır — sonrasını göremiyoruz.)
- **Dondurma (pause):** Müşteri 1–34 ay kayıp, sonra geri dönüyor. Bu churn DEĞİL — naif "bu ay yok = gitti" tanımı bu yüzden yanlış pozitif üretir. Rehberdeki "think about the reason" uyarısının cevabı budur.

`churn_labels` tablosu (müşteri başına 1 satır) dört segment tanımlar:

| Segment | Kişi | Ort. aktif ay | Ort. fatura | Açıklama |
|---|---|---|---|---|
| Sadık aktif | 49.619 | 36,0 | 62,5 | Hiç boşluksuz, sonuna kadar aktif |
| Düz churn | 107.807 | 15,5 | 48,3 | Boşluksuz gitti, dönmedi |
| Geri kazanılan (win-back) | 27.883 | 22,2 | 36,0 | Ara verdi ama 202512'de aktif |
| Dondurup giden | 14.691 | 16,6 | 32,6 | Ara(lar) verdi, sonunda yine gitti |

**Kesin churn: 122.498 kişi (%61,2).** Ayrıca en az bir kez ayrılıp geri dönen 42.574 kişi var — yani "gidenlerin" ~%28'i geri kazanılabiliyor; churn kapıdan çıkınca bitmiş bir hikâye değil.

## 2. Ana bulgular

1. **Taban ve gelir eriyor** (`01`): Aktif müşteri 200.000 → 77.502; aylık gelir 9,45M → 4,35M birim. Yeni müşteri girişi hiç yok — kayıp telafi edilmiyor.
2. **Kanama hızlanıyor** (`02`): Aylık kesin-churn oranı %2,3'ten %4,0'a düzenli tırmanıyor. Herkes aynı ayda başladığından bu, abonelik yaşı ilerledikçe ayrılma eğiliminin arttığı anlamına geliyor (taahhüt bitişi benzeri davranış). Ocak zamlarında (2024-01, 2025-01) belirgin sıçrama YOK — zam, churn tetikleyicisi değil.
3. **Hayatta kalma** (`03`): 36. ay sonunda müşterilerin %39'u ayakta.
4. **Doz-yanıt** (`04`): Ayda 0 şikayet → ertesi ay ayrılma %1,7. 1 şikayet → %6,1; 3 → %15; 6+ → %31. Şikayet sayısı tek başına en güçlü erken uyarı sinyali.
5. **Kategori hiyerarşisi** (`05`): roaming %18,0 / coverage %17,2 / billing %16,2 ile ayrılma tetikleyicisi; kalan 7 kategori ~%8'de kümeli. Billing ayrıca hacim şampiyonu (583k şikayet) → toplam etkide 1 numara.
6. **Tuzak kanıtı** (`06`): Şehir ve yaş bandı churn'ü hiç ayrıştırmıyor (tüm barlar ~%61). Modele girmeyecekler; sunumda "bilinçli reddettik" slaytı.
7. **Fatura seviyesi = sadakat göstergesi** (`07`): Sadık aktifler 62,5 birim/ay, dondurup gidenler 32,6. Ucuz paket müşterisi kaygan; yüksek paket müşterisi kalıcı. (Not: fatura kullanıma bağlı olmadığından bu "plan seviyesi" etkisi, harcama şoku değil.)
8. **Kayıp gelirin faturası** (`08`): Gidenlerin son ay faturaları toplamı ~5,87M birim/ay. Kaba LTV çerçevesi: ortalama kalan ömür ~12 ay varsayımıyla bile churn'ün maliyeti on milyonlarca birim.
9. **Jestler işe yarıyor görünüyor** (WP2'de derinleşecek): Jest/VIP kapanışlı aylarda ertesi-ay ayrılma %8,0–9,2 vs standart kapanışta %10,2. Seçilim yanlılığı şerhiyle — kimin jest aldığı rastgele değil.

## 3. WP2 için çıkarımlar

- **Hedef değişken:** müşteri-ay bazında "ertesi ay kesin ayrılma" (gap'e giriş ayrı ele alınabilir; basitlik için ilk modelde 'ayrılma' = ertesi ay yok).
- **Aday feature'lar:** son 1/3/6 ay şikayet sayısı; roaming/coverage/billing şikayet bayrakları; toplam şikayet yoğunluğu; tenure (ay); plan seviyesi (ort. fatura); geçmişte pause var mı; jest/VIP geçmişi.
- **Dışarıda bırakılanlar (kanıtlı):** city, birth_year, aylık kullanım/fatura oynaklığı (sinyal yok).
- **Split:** zaman bazlı — eğitim ≤ 202506, test 202507–202511 (202512 sansürlü, hedef üretilemez).
- **İş metriği:** "riskli ilk %10'u ara" senaryosunda yakalanan churn ve kurtarılabilir aylık gelir.

## 4. Üretilen çıktılar

- `analysis/bundlekom.duckdb` → `churn_labels` tablosu (200.000 satır, segment + etiketler)
- `analysis/figs/01…08*.png` → 8 sunumluk grafik
- Kod: `analysis/wp1_labels.py`, `analysis/wp1_eda.py`
