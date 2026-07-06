# WP4 Ön Katmanı — Retention Action Optimizer

*Tarih: 2026-07-03 · Kod: `wp4_action_optimizer.py` · Çıktılar: `action_priority_list.parquet`, `figs/action_capacity_curve.png`, `wp4_action_optimizer_results.json`*

## Amaç

WP2'nin churn risk skoru "riskli müşteri listesi" olarak kalmasın; her müşteri **beklenen iş değerine** göre önceliklendirilsin. %30 riskli ama 20 birim ödeyen müşteri ile %15 riskli ama 300 birim ödeyen müşteri aynı listede eşit değildir.

## Beklenen değer formülü

```
EV = risk_skoru × aylık_fatura × beklenen_kalan_ömür × jest_kurtarma_oranı − aksiyon_maliyeti
```

Varsayımlar (hepsi ayarlanabilir, hepsi gerekçeli):
- **Jest kurtarma oranı = 0,22** — veriden: VIP jest alan ayda ayrılma %10,2 → %8,0 (göreli %22). **GÖZLEMSEL — nedensel kanıt değildir; üretime almadan önce sahada A/B testiyle doğrulanmalıdır** (model listeyi versin, listenin rastgele yarısına jest yapılsın, fark ölçülsün).
- **Beklenen kalan ömür = 25 ay** — aylık hazard ~%4'ün tersi.
- **Aksiyon maliyeti = 5 + fatura×0,10** — arama + tek seferlik jest.

## Kapasite tablosu (test dönemi 2025-07→11, gerçekleşen sonuçlarla)

### Risk skoruna göre sıralama
| Kapasite | Aranan/ay | Yakalanan churn | Recall | Riskteki fatura/ay | Net kurtarılan LTV/ay |
|---|---|---|---|---|---|
| top %5 | 4.064 | 4.727 | %29,4 | 50.275 | 234.349 |
| top %10 | 8.128 | 7.173 | %44,6 | 63.881 | 277.526 |
| top %15 | 12.192 | 9.514 | %59,2 | 87.869 | 367.846 |
| top %20 | 16.257 | 10.408 | %64,8 | 110.305 | 441.115 |

### EV'ye göre sıralama
| Kapasite | Aranan/ay | Yakalanan churn | Recall | Riskteki fatura/ay | Net kurtarılan LTV/ay |
|---|---|---|---|---|---|
| top %5 | 4.064 | 3.682 | %22,9 | 70.114 | **319.228** |
| top %10 | 8.128 | 6.826 | %42,5 | 92.582 | **406.050** |
| top %15 | 12.192 | 9.355 | %58,2 | 105.911 | **448.128** |
| top %20 | 16.257 | 10.398 | %64,7 | 110.593 | 440.917 |

## Ana bulgu: aynı kapasite, %22–46 daha fazla kurtarılan gelir

| Kapasite | LTV (risk-sıralı) | LTV (EV-sıralı) | Kazanç |
|---|---|---|---|
| top %5 | 234k | 319k | **+%36,2** |
| top %10 | 278k | 406k | **+%46,3** |
| top %15 | 368k | 448k | **+%21,8** |
| top %20 | 441k | 441k | %0 (listeler yakınsar) |

Dikkat çekici nokta: EV sıralaması top-%10'da **daha az churn'cü yakalıyor** (6.826 vs 7.173) ama **daha çok para kurtarıyor** — çünkü ucuz-paketli kayıpları bırakıp değerli müşterilere odaklanıyor. "Recall maksimize etmek" ile "gelir maksimize etmek" farklı hedefler; iş hedefi ikincisi.

**Optimum kapasite ~%17** (`action_capacity_curve.png`): bu noktadan sonra aranan her ek müşterinin beklenen değeri, arama+jest maliyetinin altına düşüyor. "Herkesi arayalım" cevabının neden yanlış olduğunun sayısal kanıtı.

## Aksiyon kuralları (Kasım 2025 listesi, 78.631 aktif müşteri)

| Kural | Koşul | Kişi |
|---|---|---|
| Teknik öncelik + jest | risk > %15 VE roaming/coverage şikayeti | 2.242 |
| VIP kanal + jest | risk > %15 VE (fatura şikayeti VEYA medyan-üstü fatura) | 1.146 |
| Jest teklifi | risk > %15 (diğer) | — |
| Bot / self-servis yönlendir | risk %7–15 VE self-servis kategorisinde şikayet | 4.490 |
| Çözüm sonrası jest düşün | risk %7–15 (diğer) | 5.103 |
| Standart akış | risk < %7 | 65.650 |

Tam liste müşteri bazında `action_priority_list.parquet` içinde (customer_id, risk, fatura, EV, aksiyon) — copilot ekranına doğrudan beslenebilir.

## Sınırlar (tekrar, açıkça)

1. **Jest etkisi (%22) nedensel değil, gözlemseldir.** Jest alanlar rastgele seçilmemiş; seçilim yanlılığı olabilir. EV formülünün en kritik parametresi budur ve sahada randomize A/B testi olmadan üretim kararı verilmemelidir.
2. Kalan ömür (25 ay) sabit varsayıldı; segment bazında farklılaştırılabilir (ör. yüksek-paketliler daha uzun kalıyor).
3. Kapasite eğrisi test dönemi ortalamasıdır; aylık oynaklık ±%10 civarındadır.
