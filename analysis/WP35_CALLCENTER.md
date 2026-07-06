# WP3.5 — İkinci İş Problemi: Çağrı Merkezi Maliyeti ve Bot Deflection

*Tarih: 2026-07-03 · Kod: `wp35_callcenter.py` · Sonuç: `wp35_callcenter_results.json`, `figs/14_callcenter.png`*

## Problem

Müşteri başına ayda 0,5 şikayet — sektör normunun ~10 katı. 2025'te taban küçülmüşken bile **ayda ortalama 42.611 canlı destek görüşmesi** dönüyor. Her görüşme temsilci zamanı = gider. Churn gelir tarafını kanatırken, bu da gider tarafını kanatıyor.

## Yöntem

39 alt kategori, işin doğasına göre üç kovaya ayrıldı (tam liste kodda):

| Kova | Tanım | Hacim (2025 ort.) | Deflection varsayımı |
|---|---|---|---|
| **A — Self-servis** | Cevap bilgi/ayar adımı: SIM aktivasyonu, eSIM, tethering, kota, plan/fatura kalemi açıklaması… | 13.406/ay (%31) | %50 = retrieval isabeti 0,77 × botla yetinme 0,65 |
| **B — Tanı+ticket** | Saha/uzaktan müdahale gerek (sinyal yok, arıza, kurulum): bot sohbeti karşılar, tanıyı koşar, kaydı açar | 23.454/ay (%55) | %25 (yalnız sohbet kısmı otomatikleşir) |
| **C — İnsan kararı** | Para iadesi, fazla ücret itirazı — yetki/istisna gerektirir | 5.751/ay (%13) | %0 |

Önemli metodoloji notu: verideki kapanış mesajları ("teknisyen yönlendirildi" vs.) sınıflandırma için **kullanılamaz** — rastgele süs olduklarını üç bağımsız testle kanıtladık:
1. **Anlamsal imkânsızlık:** para iadesi talebi %15,7, sinyal arızası %15,8 oranında "teknisyen yönlendirildi" ile kapanıyor — aynı oran; "teknisyen gelmedi" şikayeti bile %16 "faturanıza düzeltme" ile kapanıyor.
2. **Görüşme içi tutarsızlık:** temsilci ortada "teknik ekibe kayıt açtım" da dese "modemi yeniden başlatın" da dese, kapanışta teknisyen oranı aynı (%25,2 vs %24,9) — kapanış, aynı sohbetin içeriğinden bağımsız.
3. **Davranışsal izsizlik:** kapanış tipine göre tekrar-şikayet oranı farksız (%2,9 = %2,9).

Bu yüzden sınıflama alt kategorinin doğasına göre, açık gerekçeyle yapıldı.

## Sonuç

- **Saptırılabilir görüşme: 12.566/ay** (hacmin %29'u), temsilciye hiç düşmeden bot tarafından kapatılır.
- Tasarruf (görüşme maliyeti senaryolarına göre):

| Görüşme maliyeti | Aylık tasarruf | Yıllık | 2025 gelirine oranı |
|---|---|---|---|
| 10 birim | ~126k | ~1,5M | %2,6 |
| 15 birim | ~188k | ~2,3M | %3,9 |
| 25 birim | ~314k | ~3,8M | %6,5 |

- Ek (sayıya dökülmemiş) fayda: B kovasında botun koştuğu ön tanı, temsilciye düşen görüşmeleri de kısaltır; A kovasında anında cevap müşteri deneyimini iyileştirir (churn tarafına dolaylı katkı).

## Sunum cümlesi

> "WP3'te kurduğumuz RAG sistemi tek yatırım, iki kapı: temsilci ekranında copilot churn'ü azaltıyor; müşteri ekranında self-servis bot yılda ~2,3M birim destek maliyeti kesiyor (orta senaryo). İkisinin motoru aynı embedding + bilgi bankası."

## Sınırlar

- Görüşme başına maliyet veride yok; 10/15/25 birim senaryoları ARPU'nun (%52 birim) ~%20-50'si aralığında, sektör pratiğiyle uyumlu ve sunumda ayarlanabilir gösterilecek.
- Deflection oranları varsayım — ama bileşenleri ölçülü: retrieval isabeti (0,77) bizim testimizden, botla yetinme (0,65) sektör "containment" aralığının ortası.
- C kovası bilinçli olarak sıfırda tutuldu (iade kararını bota devretmek operasyonel risk).
