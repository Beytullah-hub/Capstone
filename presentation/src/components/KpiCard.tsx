import { useEffect, useRef, useState } from 'react';

type Props = {
  value: string;
  label: string;
  accent?: boolean;
  sub?: string;
};

// Sayilari bir kez yumusakca "sayarak" gosterir; metin degerlerde direkt basar.
export default function KpiCard({ value, label, accent, sub }: Props) {
  const [shown, setShown] = useState(value);
  const done = useRef(false);

  useEffect(() => {
    if (done.current) return;
    const m = value.match(/^([^0-9]*)([\d.,]+)(.*)$/);
    if (!m) return;
    const target = parseFloat(m[2].replace(/\./g, '').replace(',', '.'));
    if (isNaN(target)) return;
    done.current = true;
    const dur = 900;
    const t0 = performance.now();
    const fmt = (x: number) => {
      const s = m[2].includes(',')
        ? x.toFixed((m[2].split(',')[1] || '').length).replace('.', ',')
        : Math.round(x).toLocaleString('tr-TR');
      return `${m[1]}${s}${m[3]}`;
    };
    const step = (t: number) => {
      const p = Math.min(1, (t - t0) / dur);
      setShown(fmt(target * (1 - Math.pow(1 - p, 3))));
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  }, [value]);

  return (
    <div className="glass flex flex-col items-center justify-center rounded-2xl px-6 py-5 text-center">
      <div className={`text-[40px] font-extrabold tabular-nums ${accent ? 'text-accent kpi-glow' : 'text-white'}`}>
        {shown}
      </div>
      <div className="mt-1 text-sm font-medium text-muted">{label}</div>
      {sub && <div className="mt-1 text-xs text-muted/70">{sub}</div>}
    </div>
  );
}
