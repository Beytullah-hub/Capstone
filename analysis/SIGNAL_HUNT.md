# Sinyal Avı — 9 Hipotez Testi

*Tarih: 2026-07-03 · Kod: `signal_hunt1.py`, `signal_hunt2.py`, `signal_hunt3.py`*

## Yakalanan gerçek sinyaller

**S1. Kronik sorun etkisi (en güçlüsü).** Son 3 ayda 3+ şikayeti olan müşterilerde: hepsi AYNI alt kategorideyse ertesi ay ayrılma %15,8; hepsi FARKLI sorunlarsa %7,7. Çıplak gradyan: aynı soruna 1 şikayet %5,0 → 2 şikayet %10,2 → 3 şikayet %19,5. **İş mesajı: müşteriyi şikayet sayısı değil, çözülmeyen aynı sorun kaçırıyor → kök neden çözümü, jest dağıtmaktan değerli.** Modele eklenince PR-AUC katkısı marjinal (+0,001; mevcut şikayet sayaçları zaten örtüyor) — yani modele değil, operasyon stratejisi slaytına giriyor.

**S2. Görüşme uzunluğu.** O ayki en uzun görüşme 2 tur → %6,7; 8 tur → %12,2 ertesi ay ayrılma. Uzayan görüşme = çözümsüzlük vekili. (Modelde zaten `turns_1m` olarak vardı.)

**S3. Win-back ekonomisi.** Ayrılma olaylarının %32'si geri dönüşle bitiyor; dönüş zamanlaması yayılmış (%40'ı 13+ ay sonra!). Kritik: geri dönenlerin ilk 6 aydaki ayrılma hızı normale çok yakın (%4,2 vs %3,9) — **geri kazanılan müşteri "kırık" değil, kampanyaya değer.**

## Yeni tuzak kanıtları (sunumdaki negatif listeye)

- **Kullanım gidişatı:** churn'den önceki 3 ayda GB düşmüyor (oran 1,008 vs 1,006) — "sessizce uzaklaşma" sinyali yok.
- **Kota şikayeti ↔ kullanım kopuk:** `data_limit_exceeded` şikayetçileri 182,6 GB, diğerleri 177,4 GB — şikayet etiketleri sayısal davranışla üretilmemiş.
- **Öfke varyantı gerçek tekrar işareti değil:** "üçüncü kez arıyorum" kalıbı, müşterinin o sorunu gerçekten 1., 2. veya 3. yaşayışında hep aynı oranda (%70) — metin rastgele.
- **Mevsimsellik yok:** roaming payı her ay ~%3,5 (yaz zirvesi yok); dondurma girişlerinde de tatil deseni yok.

## Metodolojik kapan (jüri sorusu tuzağı)

"Hiç şikayet etmeyenlerin churn'ü %96!" gibi bir bulgu çıkıyor — ama bu **survivorship bias**: hiç şikayet etmeyenler zaten 3-4 ay kalıp gitmiş müşteriler (şikayet edecek zamanları olmamış). Aynı şekilde "ilk şikayeti geç gelenler az churn ediyor" da tenure karışıklığı. Bu tür oranlar sunumda kullanılmayacak.

## Sonuç

Veri setinin churn hikâyesi dışında büyük bir gizli damarı yok; ama üç kullanışlı sinyal (kronik sorun, görüşme uzunluğu, win-back istikrarı) ve dört yeni tuzak kanıtı kazandık. Kronik sorun bulgusu WP4'te "operasyonel öneri" slaytının temeli olacak: **jest pansuman, kök neden tedavi.**
