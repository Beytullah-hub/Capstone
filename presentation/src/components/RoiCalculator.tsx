import { useState } from 'react';

// Basit, seffaf ROI hesabi — tum varsayimlar kaydiracta gorunur.
export default function RoiCalculator() {
  const [cost, setCost] = useState(15); // gorusme maliyeti (birim)
  const [save, setSave] = useState(22); // jest kurtarma orani (%)
  const [capacity, setCapacity] = useState(10); // aranan dilim (%)

  // Test donemi verisinden dogrusal enterpolasyon (riskteki fatura/ay, kapasiteye gore)
  const billAtRisk = (k: number) => {
    const pts: [number, number][] = [[5, 50275], [10, 63881], [15, 87869], [20, 110305]];
    if (k <= 5) return pts[0][1] * (k / 5);
    for (let i = 0; i < pts.length - 1; i++) {
      const [x1, y1] = pts[i], [x2, y2] = pts[i + 1];
      if (k <= x2) return y1 + ((k - x1) / (x2 - x1)) * (y2 - y1);
    }
    return pts[3][1];
  };

  const REMAIN = 25;
  const monthlyLtvSaved = billAtRisk(capacity) * (save / 100) * REMAIN;
  const calledPerMonth = Math.round(81283 * (capacity / 100) / 5) * 5;
  const actionCost = calledPerMonth * cost;
  const deflectionYearly = 12566 * cost * 12;
  const netMonthly = monthlyLtvSaved - actionCost;

  const fmt = (x: number) =>
    x >= 1e6 ? `${(x / 1e6).toFixed(1)}M` : `${Math.round(x / 1000)}k`;

  const Slider = ({ label, value, set, min, max, unit }: any) => (
    <div>
      <div className="mb-1 flex justify-between text-xs">
        <span className="font-medium text-muted">{label}</span>
        <span className="font-bold tabular-nums text-accent">{value}{unit}</span>
      </div>
      <input
        type="range" min={min} max={max} value={value}
        onChange={(e) => set(Number(e.target.value))}
        className="w-full accent-cyan-400"
      />
    </div>
  );

  return (
    <div className="glass grid grid-cols-[1.2fr_1fr] gap-6 rounded-2xl p-5">
      <div className="space-y-3">
        <span className="text-xs font-semibold tracking-wider text-muted">VARSAYIMLARI SİZ SEÇİN</span>
        <Slider label="Görüşme + jest maliyeti" value={cost} set={setCost} min={5} max={40} unit=" birim" />
        <Slider label="Jest kurtarma oranı (A/B ile doğrulanacak)" value={save} set={setSave} min={5} max={40} unit="%" />
        <Slider label="Aranan riskli dilim" value={capacity} set={setCapacity} min={5} max={20} unit="%" />
      </div>
      <div className="flex flex-col justify-center gap-2 border-l border-white/10 pl-6">
        <div>
          <div className="text-xs text-muted">Retention: net kurtarılan LTV</div>
          <div className="text-3xl font-extrabold tabular-nums text-accent">{fmt(Math.max(netMonthly, 0))} <span className="text-sm font-medium text-muted">birim/ay</span></div>
        </div>
        <div>
          <div className="text-xs text-muted">Bot deflection tasarrufu</div>
          <div className="text-2xl font-bold tabular-nums text-white">{fmt(deflectionYearly)} <span className="text-sm font-medium text-muted">birim/yıl</span></div>
        </div>
        <div className="text-[11px] text-muted/70">Aranan: ~{calledPerMonth.toLocaleString('tr-TR')} müşteri/ay · kalan ömür 25 ay varsayımı</div>
      </div>
    </div>
  );
}
