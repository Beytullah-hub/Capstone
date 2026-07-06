// Tum sunum sayilari tek kaynakta. Kaynak: capstone/analysis raporlari.
import monthlyRaw from './monthly.json';

export type MonthlyPoint = { ym: string; active: number; revenue: number };
export const monthly: MonthlyPoint[] = (monthlyRaw as any[]).map((r) => ({
  ym: String(r.ym),
  active: r.active,
  revenue: r.revenue,
}));

export const hero = {
  startCustomers: 200000,
  churnPct: 61,
  monthlyRevenueAtRisk: 5.87, // M birim/ay
  recallTop10: 44.6,
};

export const doseResponse = [
  { label: '0', churn: 1.7 },
  { label: '1', churn: 6.1 },
  { label: '2', churn: 10.6 },
  { label: '3', churn: 15.0 },
  { label: '4', churn: 19.6 },
  { label: '5', churn: 23.7 },
  { label: '6+', churn: 31.3 },
];

export const categoryRisk = [
  { cat: 'roaming', churn: 18.0, critical: true },
  { cat: 'kapsama', churn: 17.2, critical: true },
  { cat: 'fatura', churn: 16.2, critical: true },
  { cat: 'kurulum', churn: 8.4, critical: false },
  { cat: 'hız', churn: 8.3, critical: false },
  { cat: 'SIM/cihaz', churn: 8.3, critical: false },
  { cat: 'donanım', churn: 8.3, critical: false },
  { cat: 'bağlantı', churn: 8.3, critical: false },
  { cat: 'ses', churn: 8.2, critical: false },
  { cat: 'data', churn: 8.1, critical: false },
];

export const segments = [
  { name: 'Sadık aktif', n: 49619, bill: 62.5, color: '#22D3EE', desc: '36 ay kesintisiz' },
  { name: 'Düz churn', n: 107807, bill: 48.3, color: '#F87171', desc: 'Gitti, dönmedi' },
  { name: 'Geri kazanılan', n: 27883, bill: 36.0, color: '#F59E0B', desc: 'Ara verdi, döndü' },
  { name: 'Dondurup giden', n: 14691, bill: 32.6, color: '#A78BFA', desc: 'Ara verdi, yine gitti' },
];

export const deciles = [
  { d: '1', churn: 0.2 },
  { d: '2', churn: 1.3 },
  { d: '3', churn: 1.3 },
  { d: '4', churn: 2.1 },
  { d: '5', churn: 2.3 },
  { d: '6', churn: 2.3 },
  { d: '7', churn: 2.3 },
  { d: '8', churn: 2.2 },
  { d: '9', churn: 8.0 },
  { d: '10', churn: 17.6 },
];

export const importance = [
  { name: 'Kritik şikâyet (roaming/kapsama/fatura)', v: 100 },
  { name: 'Plan seviyesi (ort. fatura)', v: 9 },
  { name: 'Bu ayki fatura', v: 7 },
  { name: 'Jest/VIP geçmişi', v: 2 },
  { name: 'Görüşme uzunluğu', v: 1 },
];

export const retrieval = [
  { set: 'Şablon sorgular', tfidf: 100.0, bge: 99.2 },
  { set: 'Gerçekçi parafrazlar', tfidf: 49.6, bge: 76.9 },
];

export const deflection = {
  buckets: [
    { name: 'A — Self-servis', monthly: 13406, pct: 31, defl: 50, color: '#22D3EE', desc: 'Bilgi & ayar: SIM, kota, fatura kalemi' },
    { name: 'B — Tanı + ticket', monthly: 23454, pct: 55, defl: 25, color: '#3B82F6', desc: 'Arıza: bot karşılar, kaydı açar' },
    { name: 'C — İnsan kararı', monthly: 5751, pct: 13, defl: 0, color: '#94A3B8', desc: 'İade & itiraz: bota devredilmez' },
  ],
  totalMonthly: 42611,
  deflectedMonthly: 12566,
  deflectionPct: 29,
  savings: [
    { cost: 10, yearly: 1.5 },
    { cost: 15, yearly: 2.3 },
    { cost: 25, yearly: 3.8 },
  ],
};

export const traps = [
  { title: 'Demografi Modeli', evidence: 'Churn her şehirde ~%61, her yaşta aynı. Modele katkı: 0,0000', tag: 'sinyal yok' },
  { title: 'Metin Classifier', evidence: '2,16M şikâyette yalnızca 78 benzersiz cümle — sözlük tablosu %100 alır', tag: 'ezber' },
  { title: 'Sentiment Analizi', evidence: 'Öfke kalıbı churn farkı yaratmıyor (%9,7 = %9,7)', tag: 'fark yok' },
  { title: 'Anomali Tespiti', evidence: 'Şikâyet ayında fatura, normalin 1,002 katı — sıçrama yok', tag: 'sinyal yok' },
  { title: 'Zaman Serisi Tahmini', evidence: 'Seriler düz; tek hareket Ocak zam basamağı', tag: 'öngörü yok' },
];

export const actionOptimizer = {
  evGainTop10: 46,
  optimalCapacity: 17,
};

export const model = {
  rocAuc: 0.783,
  prAuc: 0.181,
  baseRate: 3.95,
  callsPerMonth: 8130,
  recall: 44.6,
  lift: 4.5,
};
