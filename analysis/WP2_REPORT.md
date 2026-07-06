# WP2 — Churn Erken Uyarı Modeli

*Tarih: 2026-07-03 · Kod: `wp2_features.py`, `wp2_model.py`, `wp2_figs.py` · Sonuçlar: `wp2_results.json`*

## 1. Kurulum

- **Birim / hedef:** müşteri-ay; "bu müşteri ertesi ay faturasız mı?" (ayrılma + dondurma birlikte; ikisi de aksiyon gerektirir). 4.245.752 satır, %3,95 pozitif.
- **Sızıntı yok:** her satırdaki feature'lar yalnızca o ay sonuna kadarki bilgiyi kullanır.
- **Split zaman bazlı:** eğitim ≤ 2025-06 (3,84M satır), test 2025-07 → 2025-11 (406k satır). 2025-12 sansürlü olduğu için dışarıda.
- **Feature'lar (16):** şikayet sayıları (1/3/6 ay), kritik kategori sayıları (roaming+coverage+billing ve tek tek), görüşme uzunluğu, jest/VIP kapanış geçmişi, abonelik yaşı, aktif ay sayısı, geçmiş dondurma, bu ayki fatura, plan seviyesi (bugüne kadarki ort. fatura).
- **Bilinçli dışarıda:** city, birth_year — ama kanıt için ayrıca eklenmiş bir varyant eğitildi.

## 2. Sonuçlar (test dönemi)

| Model | ROC-AUC | PR-AUC |
|---|---|---|
| Lojistik regresyon (baseline) | 0,774 | 0,179 |
| Gradient Boosting (seçilen) | **0,783** | **0,181** |
| GB + şehir + doğum yılı | 0,783 | 0,181 |

Üç okuma:
1. Temel oran %3,95 iken PR-AUC 0,18 → skorun tepe dilimi gerçek riski yoğunlaştırıyor (en üst %10 dilimde gerçekleşen ayrılma %17,6, en alt dilimde %0,2 — `12_score_deciles.png`).
2. GB, lojistiğe yalnızca marjinal üstün → ilişki büyük ölçüde doğrusal/basit; **sunumda "basit, açıklanabilir model yetiyor" mesajı** verilebilir.
3. **Demografi kelimenin tam anlamıyla sıfır katkı** (PR-AUC 0,1812 → 0,1812) → tuzak hipotezi modellemeyle de doğrulandı (`10_model_comparison.png`).

## 3. Modeli ne çalıştırıyor?

Permutasyon önemi (`11_feature_importance.png`): **bu ayki kritik şikayet sayısı (roaming/coverage/billing) tek başına dominant** (0,140); ardından plan seviyesi (0,012) ve bu ayki fatura (0,010). Lojistik katsayılar aynı hikâyeyi anlatıyor: kritik şikayet (+), fatura/plan seviyesi (−, ucuz paket riskli), jest almış olmak son 3 ayda (−, koruyucu).

Dürüstlük notu: `tier_1m` katsayısı pozitif çünkü jest, şikayet eden müşteriye verilir (seçilim); nedensel "jest zararlı" okuması yanlış olur.

## 4. İş değeri: "En riskli %10'u ara" senaryosu

Test döneminde her ay skor sıralamasıyla hedefleme (`09_gains_curve.png`):

| Aranan dilim | Kişi/ay | Yakalanan churn | Precision | Riskteki aylık fatura |
|---|---|---|---|---|
| top %5 | ~4.060 | %29,4 | %23,3 | ~50.300 birim |
| **top %10** | **~8.130** | **%44,6** | **%17,6** | **~63.900 birim** |
| top %20 | ~16.260 | %64,8 | %12,8 | ~110.300 birim |

**ROI iskeleti** (sunumda ayarlanabilir varsayımlarla):
- Jest etkisi veriden: VIP jest alan ayda ayrılma %10,2 → %8,0 ⇒ göreli ~%22 kurtarma oranı.
- Kurtarılan müşterinin beklenen kalan ömrü: aylık tehlike ~%4 ⇒ ~25 ay.
- top %10 için: 63.900 × %22 ≈ **14.100 birim/ay fatura kurtarma**; ömür değeriyle ≈ 63.900 × 0,22 × 25 ≈ **~350.000 birim LTV / aylık kampanya kohortu**.
- Maliyet tarafı: ~8.130 arama + jest maliyeti; jest = bir faturanın ~%10'u varsayımıyla ~40k/ay → pozitif ROI. (Tüm varsayımlar tek slaytta şeffaf gösterilecek.)

## 5. Sınırlar (jüri sorusu gelmeden söyle)

- Veri sentetik; sinyal gerçek hayattakinden daha temiz. Gerçek veride PR-AUC bu kadar kolay gelmez.
- "Ertesi ay yok" hedefi dondurmayı da içerir; dondurmaların ~%65'i geri dönüyor ama aksiyon (arama/jest) her iki durumda da mantıklı.
- Jest kurtarma oranı (%22) gözlemsel — nedensel kanıt için A/B testi önerisi sunumda yer almalı ("model listeyi versin, sahada rastgele yarısına jest yapılsın").

## 6. Çıktılar

- `features` tablosu (duckdb) — 4,25M satır, 16 feature + hedef
- `wp2_results.json`, `wp2_test_scores.parquet`
- Grafikler: `09_gains_curve.png`, `10_model_comparison.png`, `11_feature_importance.png`, `12_score_deciles.png`
