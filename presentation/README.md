# Bundlekom Capstone — Final Sunumu (Web App)

Koyu temalı, 16:9, klavyeyle gezilen iş odaklı sunum uygulaması.
React + Vite + TypeScript + TailwindCSS + Recharts + Framer Motion.

## Çalıştırma

```bash
cd capstone/presentation
npm install
npm run dev
```

Tarayıcıda `http://localhost:5173` açılır. `npm run dev` hem sunumu hem de canlı
retrieval demo sunucusunu (port 5175) birlikte başlatır.

## Canlı retrieval demosu (opsiyonel)

Slide 10'daki copilot demosu, DeepInfra `bge-m3` embedding API'siyle canlı arama yapabilir:

1. `.env.local.example` dosyasını `.env.local` olarak kopyala.
2. `DEEPINFRA_API_KEY` değerini doldur.
3. `npm run dev`'i yeniden başlat.

Anahtar yalnızca yerel Node sunucusunda okunur; tarayıcı paketine **girmez**.
Anahtar yoksa veya API yanıt vermezse demo otomatik olarak kayıtlı vakalara düşer
("KAYITLI DEMO" rozeti) — **sunum asla bozulmaz.**

## Klavye kısayolları

| Tuş | İşlev |
|---|---|
| `→` / `Space` / `PageDown` | Sonraki slide |
| `←` / `PageUp` | Önceki slide |
| `Home` / `End` | İlk / son slide |
| `F` | Tam ekran |

Ekranın sol/sağ kenarına tıklayarak da gezilebilir.

## Yapı

- `src/data/metrics.ts` — sunumdaki tüm sayılar (tek kaynak; kaynağı `capstone/analysis` raporları)
- `src/data/slides.tsx` — 16 slide'ın tanımı
- `src/data/demoCases.ts` — copilot demo vakaları (fallback)
- `server/index.mjs` — canlı retrieval backend'i (embedding + kosinüs araması)
- `server/data/` — 1.000 dokümanın bge-m3 vektörleri + meta
- `SPEAKER_NOTES.md` — slide başına 30–45 sn konuşma metni

## Konuşma süresi

16 slide ≈ 8–10 dakika. Akış: Keşif (2–6) → Model (7–8) → Aksiyon (9) →
Demo (10–11) → Ekonomi (12) → Güven (13) → Mimari (14) → Etki (15).
