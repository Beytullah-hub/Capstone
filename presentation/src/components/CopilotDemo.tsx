import { useEffect, useState } from 'react';
import { demoCases, DemoCase, DemoDoc } from '../data/demoCases';
import { checkHealth, retrieve } from '../lib/retrievalApi';
import { fallbackMatch } from '../lib/fallbackRetrieval';

const riskColor = (r: number) => (r > 0.15 ? '#F87171' : r > 0.07 ? '#F59E0B' : '#22D3EE');

// WP4 aksiyon kurallari: risk + kategori -> oneri (action_priority_list ile ayni mantik)
const SELF_SERVE = new Set([
  'sim_activation', 'esim_setup', 'device_unlock', 'tethering_issue', 'data_limit_exceeded',
  'voicemail_issue', 'firmware_issue', 'roaming_activation', 'roaming_charges',
  'plan_mismatch', 'unexpected_fee',
]);

function actionFor(risk: number, category: string): string {
  const [cat, sub] = category.split('/').map((s) => s.trim());
  if (risk > 0.15 && (cat === 'roaming' || cat === 'coverage')) return 'Teknik öncelik + jest teklif et';
  if (risk > 0.15 && cat === 'billing') return 'VIP kanala aktar + jest teklif et';
  if (risk > 0.15) return 'VIP kanala aktar + jest teklif et + teknik kayıt aç';
  if (risk > 0.07 && SELF_SERVE.has(sub)) return 'Bot / self-servis yönlendirmesi uygun';
  if (risk > 0.07) return 'Teknik öncelik ver + çözüm sonrası jest düşün';
  return 'Standart akış yeterli';
}

function draftFor(message: string, category: string, risk: number, action: string): string {
  const [cat] = category.split('/').map((s) => s.trim());
  const topic =
    cat === 'roaming' ? 'yurt dışı kullanım ve roaming'
      : cat === 'coverage' ? 'kapsama / sinyal'
        : cat === 'billing' ? 'fatura ve ücret'
          : 'ilettiğiniz konu';
  const riskText = risk > 0.15 ? 'yüksek öncelikli' : risk > 0.07 ? 'orta öncelikli' : 'standart öncelikli';
  const customerText = message.trim() ? `“${message.trim().slice(0, 120)}”` : 'mesajınızı';

  return `Merhaba, ${customerText} talebinizi ${topic} başlığı altında inceledim. Bu kaydı ${riskText} olarak ele alıyorum; önerilen aksiyon: ${action}. İlgili çözüm adımlarını kontrol edip hesabınızda gerekli incelemeyi başlatıyorum. Sonucu netleştirir netleştirmez sizi bilgilendireceğiz.`;
}

function RiskGauge({ risk }: { risk: number }) {
  const pct = Math.min(risk * 100, 100);
  const color = riskColor(risk);
  return (
    <div>
      <div className="mb-1 flex items-baseline justify-between">
        <span className="text-xs font-semibold tracking-wider text-muted">CHURN RİSKİ</span>
        <span className="text-3xl font-extrabold tabular-nums" style={{ color }}>
          %{(risk * 100).toFixed(risk < 0.1 ? 1 : 0)}
        </span>
      </div>
      <div className="h-2.5 rounded-full bg-panel">
        <div className="h-full rounded-full transition-all duration-700" style={{ width: `${Math.max(pct * 2.2, 4)}%`, background: color }} />
      </div>
    </div>
  );
}

export default function CopilotDemo() {
  const [active, setActive] = useState<DemoCase>(demoCases[0]);
  const [message, setMessage] = useState(demoCases[0].message);
  const [docs, setDocs] = useState<DemoDoc[]>(demoCases[0].topDocs);
  const [category, setCategory] = useState(demoCases[0].category);
  const [action, setAction] = useState(demoCases[0].suggestedAction);
  const [draftReply, setDraftReply] = useState(demoCases[0].agentReply);
  const [live, setLive] = useState(false);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    checkHealth().then(setLive);
  }, []);

  const selectCase = (c: DemoCase) => {
    setActive(c);
    setMessage(c.message);
    setDocs(c.topDocs);
    setCategory(c.category);
    setAction(c.suggestedAction);
    setDraftReply(c.agentReply);
  };

  const updateLocalDraft = (nextMessage: string) => {
    const matchedCase = fallbackMatch(nextMessage);
    const nextAction = actionFor(matchedCase.risk, matchedCase.category);
    setActive(matchedCase);
    setDocs(matchedCase.topDocs);
    setCategory(matchedCase.category);
    setAction(nextAction);
    setDraftReply(draftFor(nextMessage, matchedCase.category, matchedCase.risk, nextAction));
  };

  const run = async () => {
    setBusy(true);
    const matchedCase = fallbackMatch(message);
    const res = live ? await retrieve(message) : null;
    setActive(matchedCase);
    if (res) {
      const nextAction = actionFor(matchedCase.risk, res.category);
      setDocs(res.topDocs);
      setCategory(res.category);
      // aksiyon = secili musterinin riski + canli bulunan kategori (WP4 kurallari)
      setAction(nextAction);
      setDraftReply(draftFor(message, res.category, matchedCase.risk, nextAction));
    } else {
      const nextAction = actionFor(matchedCase.risk, matchedCase.category);
      setDocs(matchedCase.topDocs);
      setCategory(matchedCase.category);
      setAction(nextAction);
      setDraftReply(draftFor(message, matchedCase.category, matchedCase.risk, nextAction));
      if (live) setLive(false);
    }
    setBusy(false);
  };

  return (
    <div className="flex min-h-0 flex-col">
      <div className="mb-3 flex items-center justify-between">
        <div className="flex gap-2">
          {demoCases.map((c) => (
            <button
              key={c.id}
              onClick={() => selectCase(c)}
              className={`rounded-full px-4 py-1.5 text-xs font-semibold transition-colors ${
                active.id === c.id ? 'bg-accent text-ink' : 'glass text-muted hover:text-white'
              }`}
            >
              {c.label}
            </button>
          ))}
        </div>
        <span
          className={`rounded-full px-3 py-1 text-[11px] font-bold tracking-wider ${
            live ? 'bg-emerald-400/15 text-emerald-300' : 'bg-white/10 text-muted'
          }`}
        >
          {live ? '● CANLI RETRIEVAL' : '○ KAYITLI DEMO'}
        </span>
      </div>

      <div className="grid min-h-0 flex-1 grid-cols-[1.1fr_1.3fr_1.1fr] gap-4">
        {/* Sol: musteri mesaji */}
        <div className="glass flex min-h-0 flex-col rounded-2xl p-4">
          <span className="mb-2 text-xs font-semibold tracking-wider text-muted">MÜŞTERİ MESAJI</span>
          <textarea
            value={message}
            onChange={(e) => {
              setMessage(e.target.value);
              updateLocalDraft(e.target.value);
            }}
            className="min-h-[80px] flex-1 resize-none rounded-lg bg-ink/70 p-3 text-[15px] leading-relaxed text-white outline-none ring-1 ring-white/10 focus:ring-accent/50"
          />
          <button
            onClick={run}
            disabled={busy}
            className="mt-3 rounded-lg bg-accent py-2 text-sm font-bold text-ink transition-opacity hover:opacity-90 disabled:opacity-40"
          >
            {busy ? 'Aranıyor…' : 'Copilot\'a sor'}
          </button>
        </div>

        {/* Orta: dokumanlar */}
        <div className="glass flex min-h-0 flex-col rounded-2xl p-4">
          <div className="mb-2 flex items-center justify-between">
            <span className="text-xs font-semibold tracking-wider text-muted">GETİRİLEN ÇÖZÜM DOKÜMANLARI</span>
            <span className="rounded bg-accent2/20 px-2 py-0.5 text-[11px] font-medium text-accent2">{category}</span>
          </div>
          <div className="flex min-h-0 flex-1 flex-col gap-2 overflow-auto">
            {docs.map((d, i) => (
              <div key={d.document_id} className={`rounded-lg p-3 ring-1 ${i === 0 ? 'bg-accent/10 ring-accent/40' : 'bg-ink/50 ring-white/10'}`}>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-bold text-white">{i + 1}. {d.title}</span>
                  <span className="text-xs tabular-nums text-muted">{d.document_id} · {d.score.toFixed(2)}</span>
                </div>
                <p className="mt-1 text-xs text-muted">{d.excerpt}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Sag: risk + aksiyon + yanit */}
        <div className="glass flex min-h-0 flex-col gap-3 overflow-auto rounded-2xl p-4">
          <RiskGauge risk={active.risk} />
          <div>
            <span className="text-xs font-semibold tracking-wider text-muted">NEDEN RİSKLİ?</span>
            <ul className="mt-1 space-y-1">
              {active.riskReasons.map((r, i) => (
                <li key={i} className="text-xs leading-snug text-muted">• {r}</li>
              ))}
            </ul>
          </div>
          <div className="rounded-lg p-3 ring-1 ring-warn/40" style={{ background: 'rgba(245,158,11,0.08)' }}>
            <span className="text-xs font-semibold tracking-wider text-warn">ÖNERİLEN AKSİYON</span>
            <p className="mt-1 text-sm font-bold text-white">{action}</p>
          </div>
          <div className="min-h-0 flex-1 overflow-auto rounded-lg bg-ink/50 p-3 ring-1 ring-white/10">
            <span className="text-xs font-semibold tracking-wider text-muted">TASLAK YANIT</span>
            <p className="mt-1 text-xs leading-relaxed text-white/85">{draftReply}</p>
          </div>
        </div>
      </div>
    </div>
  );
}
