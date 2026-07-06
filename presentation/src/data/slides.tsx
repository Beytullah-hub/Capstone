import { ReactNode } from 'react';
import {
  AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, Cell, ReferenceLine, LabelList,
} from 'recharts';
import Slide from '../components/Slide';
import KpiCard from '../components/KpiCard';
import ChartCard from '../components/ChartCard';
import InsightCard from '../components/InsightCard';
import TrapCard from '../components/TrapCard';
import CopilotDemo from '../components/CopilotDemo';
import RoiCalculator from '../components/RoiCalculator';
import ArchitectureDiagram from '../components/ArchitectureDiagram';
import {
  monthly, hero, doseResponse, categoryRisk, segments, deciles, importance,
  retrieval, deflection, traps, actionOptimizer, model,
} from './metrics';

const AXIS = { stroke: '#94A3B8', fontSize: 12 } as const;
const GRID = 'rgba(148,163,184,0.12)';
const TIP = {
  contentStyle: { background: '#111827', border: '1px solid rgba(148,163,184,0.25)', borderRadius: 8, color: '#fff' },
  labelStyle: { color: '#94A3B8' },
} as const;

export type SlideDef = { section: string; element: ReactNode };

export const slides: SlideDef[] = [
  // ---- 1 HERO ----
  {
    section: '',
    element: (
      <div className="flex h-full flex-col items-center justify-center px-16 text-center">
        <div className="mb-3 text-sm font-semibold tracking-[0.3em] text-accent">BUNDLEKOM CAPSTONE · BUSINESS VIEW</div>
        <h1 className="max-w-4xl text-[56px] font-extrabold leading-tight">
          Bundlekom&rsquo;da Müşteri Kaybını <span className="text-accent">Aksiyona</span> Dönüştürmek
        </h1>
        <p className="mt-4 text-xl text-muted">
          Churn erken uyarı modeli + temsilci copilot&rsquo;u + self-servis bot ekonomisi
        </p>
        <div className="mt-10 grid w-full max-w-4xl grid-cols-4 gap-4">
          <KpiCard value="200.000" label="Başlangıç müşterisi" />
          <KpiCard value="%61" label="36 ayda müşteri kaybı" accent />
          <KpiCard value="5,87M" label="Aylık gelir riski (birim)" />
          <KpiCard value="%44,6" label="Churn yakalama (top %10)" accent />
        </div>
      </div>
    ),
  },

  // ---- 2 KESIF HIKAYESI ----
  {
    section: 'KEŞİF',
    element: (
      <Slide section="KEŞİF" title="Problem Bize Verilmedi — Veriden Çıkardık" takeaway="Önce problemi bulduk, sonra çözdük.">
        <div className="flex h-full flex-col justify-center gap-10">
          <p className="max-w-3xl text-2xl leading-relaxed text-muted">
            Elimize bir hedef değişken ya da net bir problem tanımı verilmedi. İlk işimiz,
            4,3 milyon fatura kaydı ve 2,16 milyon destek görüşmesinin içinden{' '}
            <span className="font-semibold text-white">gerçek iş problemini bulmaktı.</span>
          </p>
          <div className="flex items-center gap-2">
            {['Veri denetimi', 'Tuzakları eleme', 'Churn keşfi', 'Risk modeli', 'Copilot', 'ROI'].map((s, i) => (
              <div key={s} className="flex items-center gap-2">
                <div className={`glass rounded-xl px-5 py-4 text-center ${i >= 2 ? 'ring-1 ring-accent/40' : ''}`}>
                  <div className="text-xs text-muted">{String(i + 1).padStart(2, '0')}</div>
                  <div className={`text-sm font-bold ${i >= 2 ? 'text-accent' : 'text-white'}`}>{s}</div>
                </div>
                {i < 5 && <span className="text-accent/60">→</span>}
              </div>
            ))}
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 3 TABAN ERIYOR ----
  {
    section: 'KEŞİF',
    element: (
      <Slide
        section="KEŞİF"
        title="Müşteri Tabanı Hızla Küçülüyor"
        takeaway="36 ayda müşterilerin %61'i gitti; yeni müşteri girişi sıfır."
        details={<p>Kesin churn tanımı: son faturalı ay &lt; Aralık 2025 ve geri dönüş yok. 122.498 müşteri. Aylık churn oranı %2,3 → %4,0 (kanama hızlanıyor). Ocak zam ayları grafikte işaretli — sıçrama yok.</p>}
      >
        <ChartCard title="Aktif müşteri ve aylık gelir (Oca 2023 – Ara 2025)" insight="Kayıp telafi edilmiyor: gelir 9,45M'den 4,35M'e.">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={monthly} margin={{ top: 10, right: 10, bottom: 0, left: 0 }}>
              <defs>
                <linearGradient id="gAct" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#22D3EE" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="#22D3EE" stopOpacity={0.02} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke={GRID} vertical={false} />
              <XAxis dataKey="ym" tick={AXIS} interval={5} axisLine={false} tickLine={false} />
              <YAxis yAxisId="l" tick={AXIS} axisLine={false} tickLine={false} tickFormatter={(v) => `${v / 1000}K`} />
              <YAxis yAxisId="r" orientation="right" tick={AXIS} axisLine={false} tickLine={false} tickFormatter={(v) => `${(v / 1e6).toFixed(0)}M`} />
              <Tooltip {...TIP} formatter={(v: number, n: string) => [n === 'Aktif müşteri' ? v.toLocaleString('tr-TR') : `${(v / 1e6).toFixed(2)}M`, n]} />
              <Legend wrapperStyle={{ color: '#94A3B8', fontSize: 13 }} />
              <ReferenceLine yAxisId="l" x="202401" stroke="rgba(245,158,11,0.4)" strokeDasharray="4 4" />
              <ReferenceLine yAxisId="l" x="202501" stroke="rgba(245,158,11,0.4)" strokeDasharray="4 4" />
              <Area yAxisId="l" type="monotone" dataKey="active" name="Aktif müşteri" stroke="#22D3EE" strokeWidth={2.5} fill="url(#gAct)" />
              <Area yAxisId="r" type="monotone" dataKey="revenue" name="Aylık gelir" stroke="#F87171" strokeWidth={2} fill="transparent" strokeDasharray="6 4" />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>
      </Slide>
    ),
  },

  // ---- 4 SUCLU DENEYIM ----
  {
    section: 'KEŞİF',
    element: (
      <Slide
        section="KEŞİF"
        title="Suçlu Zam Değil, Deneyim"
        takeaway="Müşteri zam geldi diye değil, çözülmeyen deneyim biriktiği için gidiyor."
      >
        <div className="grid h-full grid-cols-[1.5fr_1fr] gap-5">
          <ChartCard title="O ayki şikâyet sayısı → ertesi ay ayrılma olasılığı" insight="Her ek şikâyet riski katlıyor: %1,7'den %31,3'e.">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={doseResponse} margin={{ top: 24, right: 10, bottom: 0, left: 0 }}>
                <CartesianGrid stroke={GRID} vertical={false} />
                <XAxis dataKey="label" tick={AXIS} axisLine={false} tickLine={false} label={{ value: 'şikâyet sayısı', position: 'insideBottom', offset: -2, fill: '#64748B', fontSize: 11 }} />
                <YAxis tick={AXIS} axisLine={false} tickLine={false} tickFormatter={(v) => `%${v}`} />
                <Tooltip {...TIP} formatter={(v: number) => [`%${v}`, 'ayrılma']} />
                <Bar dataKey="churn" radius={[6, 6, 0, 0]}>
                  <LabelList dataKey="churn" position="top" formatter={(v: number) => `%${v}`} fill="#fff" fontSize={12} />
                  {doseResponse.map((d, i) => (
                    <Cell key={i} fill={i === 0 ? '#475569' : `rgba(248,113,113,${0.45 + i * 0.09})`} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
          <div className="flex flex-col justify-center gap-4">
            <InsightCard icon="📈" title="Ocak zamları var" text="47 → 53 → 57 birim: her yıl belirgin zam adımı." tone="neutral" />
            <InsightCard icon="✕" title="Ama churn sıçraması yok" text="Zam aylarında ayrılma oranı kıpırdamıyor. Fiyat, kaybın tetikleyicisi değil." tone="accent" />
            <InsightCard icon="⚠" title="Asıl tetik: biriken şikâyet" text="Ayrılmaların işareti, aynı ay içindeki çözümsüz destek deneyimi." tone="warn" />
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 5 HER SIKAYET ESIT DEGIL ----
  {
    section: 'KEŞİF',
    element: (
      <Slide
        section="KEŞİF"
        title="Her Şikâyet Eşit Değil"
        takeaway="Operasyon önceliği hacme göre değil, kaybettirme gücüne göre verilmeli."
      >
        <ChartCard title="Şikâyet kategorisine göre ertesi ay ayrılma olasılığı" insight="Roaming, kapsama ve fatura şikâyetleri müşteri kaybettiriyor — diğer 7 kategori değil.">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={categoryRisk} layout="vertical" margin={{ top: 0, right: 50, bottom: 0, left: 10 }}>
              <CartesianGrid stroke={GRID} horizontal={false} />
              <XAxis type="number" tick={AXIS} axisLine={false} tickLine={false} tickFormatter={(v) => `%${v}`} />
              <YAxis type="category" dataKey="cat" tick={{ ...AXIS, fontSize: 13 }} width={90} axisLine={false} tickLine={false} />
              <Tooltip {...TIP} formatter={(v: number) => [`%${v}`, 'ayrılma']} />
              <ReferenceLine x={1.7} stroke="#64748B" strokeDasharray="4 4" label={{ value: 'şikâyetsiz ay: %1,7', fill: '#64748B', fontSize: 11, position: 'insideBottomRight' }} />
              <Bar dataKey="churn" radius={[0, 6, 6, 0]}>
                <LabelList dataKey="churn" position="right" formatter={(v: number) => `%${v}`} fill="#fff" fontSize={12} />
                {categoryRisk.map((d, i) => (
                  <Cell key={i} fill={d.critical ? '#F87171' : '#334E68'} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </Slide>
    ),
  },

  // ---- 6 DOGRU CHURN TANIMI ----
  {
    section: 'KEŞİF',
    element: (
      <Slide
        section="KEŞİF"
        title="Doğru Churn Tanımı"
        takeaway="Churn tanımı iş kararını doğrudan etkiler: yanlış tanım, yanlış kampanya."
        details={<p>Ayrılma olaylarının %32'si geri dönüşle bitiyor; dönenlerin ayrılma hızı normal müşteriyle aynı (%4,2 vs %3,9) — win-back kampanyası veriyle savunulabilir.</p>}
      >
        <div className="flex h-full flex-col justify-center gap-8">
          <p className="text-2xl text-muted">
            &ldquo;Fatura yok = gitti&rdquo; <span className="font-bold text-danger">yanlış</span> —{' '}
            <span className="font-bold text-white">42.574 müşteri</span> ara verip geri dönüyor.
          </p>
          <div className="grid grid-cols-4 gap-4">
            {segments.map((s) => (
              <div key={s.name} className="glass rounded-2xl p-5" style={{ borderTop: `3px solid ${s.color}` }}>
                <div className="text-lg font-bold" style={{ color: s.color }}>{s.name}</div>
                <div className="mt-2 text-3xl font-extrabold tabular-nums text-white">{s.n.toLocaleString('tr-TR')}</div>
                <div className="text-xs text-muted">kişi · ort. fatura {s.bill.toLocaleString('tr-TR')} birim</div>
                <div className="mt-2 text-sm text-muted">{s.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 7 EARLY WARNING ----
  {
    section: 'MODEL',
    element: (
      <Slide
        section="MODEL"
        title="Erken Uyarı: Her Müşteriye Aylık Risk Skoru"
        takeaway="Model tüm müşterileri değil, operasyonun arayabileceği küçük ve doğru grubu seçiyor."
        details={<p>Gradient Boosting: ROC-AUC {model.rocAuc} · PR-AUC {model.prAuc}. Lojistik regresyon neredeyse aynı → ilişki büyük ölçüde doğrusal, basit model yeterli. Zaman bazlı test: eğitim ≤ Haz 2025, test Tem–Kas 2025. Kanıt: <img src="/figs/09_gains_curve.png" alt="gains" className="mt-2 max-h-56 rounded" /></p>}
      >
        <div className="grid h-full grid-cols-[1.5fr_1fr] gap-5">
          <ChartCard title="Risk skoru dilimlerine göre gerçekleşen ayrılma (test dönemi)" insight="Skor gerçeği buluyor: en riskli dilimde %17,6; en güvenlide %0,2.">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={deciles} margin={{ top: 24, right: 10, bottom: 0, left: 0 }}>
                <CartesianGrid stroke={GRID} vertical={false} />
                <XAxis dataKey="d" tick={AXIS} axisLine={false} tickLine={false} label={{ value: 'risk dilimi (1=düşük, 10=yüksek)', position: 'insideBottom', offset: -2, fill: '#64748B', fontSize: 11 }} />
                <YAxis tick={AXIS} axisLine={false} tickLine={false} tickFormatter={(v) => `%${v}`} />
                <Tooltip {...TIP} formatter={(v: number) => [`%${v}`, 'gerçekleşen ayrılma']} />
                <ReferenceLine y={model.baseRate} stroke="#F59E0B" strokeDasharray="4 4" label={{ value: `ortalama %${model.baseRate}`, fill: '#F59E0B', fontSize: 11, position: 'insideTopLeft' }} />
                <Bar dataKey="churn" radius={[6, 6, 0, 0]}>
                  <LabelList dataKey="churn" position="top" formatter={(v: number) => (v >= 2 ? `%${v}` : '')} fill="#fff" fontSize={11} />
                  {deciles.map((d, i) => (
                    <Cell key={i} fill={i >= 8 ? '#22D3EE' : '#334E68'} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
          <div className="flex flex-col justify-center gap-4">
            <KpiCard value="8.130" label="aranan müşteri / ay (top %10)" />
            <KpiCard value="%44,6" label="gidenlerin yakalanan payı" accent />
            <KpiCard value="4,5×" label="rastgele aramadan verimli" />
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 8 RISK ACIKLANABILIR ----
  {
    section: 'MODEL',
    element: (
      <Slide
        section="MODEL"
        title="Risk Açıklanabilir"
        takeaway="Kötü deneyim + düşük plan seviyesi = yüksek kayıp riski. Demografi değil, deneyim belirleyici."
        details={<p>Permütasyon önemi (PR-AUC katkısı): kritik şikâyet 0,140 · plan seviyesi 0,012 · bu ayki fatura 0,010. Şehir+doğum yılı eklenince PR-AUC değişimi: 0,1812 → 0,1812. Kanıt: <img src="/figs/06_decoy_city_age.png" alt="decoy" className="mt-2 max-h-56 rounded" /></p>}
      >
        <div className="grid h-full grid-cols-[1.5fr_1fr] gap-5">
          <ChartCard title="Modeli ne besliyor? (göreli önem)" insight="Tek başına en güçlü işaret: bu ayki kritik kategori şikâyeti.">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={importance} layout="vertical" margin={{ top: 0, right: 50, bottom: 0, left: 10 }}>
                <CartesianGrid stroke={GRID} horizontal={false} />
                <XAxis type="number" tick={AXIS} axisLine={false} tickLine={false} hide />
                <YAxis type="category" dataKey="name" tick={{ ...AXIS, fontSize: 12 }} width={240} axisLine={false} tickLine={false} />
                <Tooltip {...TIP} formatter={(v: number) => [v, 'göreli önem']} />
                <Bar dataKey="v" radius={[0, 6, 6, 0]} fill="#22D3EE">
                  <LabelList dataKey="v" position="right" fill="#94A3B8" fontSize={11} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
          <div className="flex flex-col justify-center gap-4">
            <InsightCard icon="💬" title="Kritik şikâyet" text="Roaming / kapsama / fatura şikâyeti olan ay, riskin en güçlü işareti." tone="accent" />
            <InsightCard icon="💳" title="Plan seviyesi" text="Ucuz paket müşterisi kaygan: sadıklar 62,5 birim, dondurup gidenler 32,6 birim ödüyor." tone="accent" />
            <InsightCard icon="🚫" title="Şehir & doğum yılı: tuzak" text="Churn her şehirde ~%61, her yaşta aynı. Modele ekleyince katkı: sıfır." tone="warn" />
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 9 AKSIYON MOTORU ----
  {
    section: 'AKSİYON',
    element: (
      <Slide
        section="AKSİYON"
        title="Skor Liste Değil, Aksiyon Üretir"
        takeaway="Aynı çağrı kapasitesiyle +%46 daha fazla kurtarılan gelir: değer bazlı önceliklendirme."
        details={<p>Beklenen değer = risk × fatura × kalan ömür (25 ay) × jest kurtarma (0,22, gözlemsel) − aksiyon maliyeti. Optimum çağrı kapasitesi ~%{actionOptimizer.optimalCapacity}. Kanıt: <img src="/figs/action_capacity_curve.png" alt="capacity" className="mt-2 max-h-56 rounded" /></p>}
      >
        <div className="flex h-full flex-col justify-center gap-6">
          <div className="flex items-center gap-3 text-xl text-muted">
            <span className="glass rounded-lg px-4 py-2 font-semibold text-white">Risk skoru</span>
            <span className="text-accent">×</span>
            <span className="glass rounded-lg px-4 py-2 font-semibold text-white">Müşteri değeri</span>
            <span className="text-accent">×</span>
            <span className="glass rounded-lg px-4 py-2 font-semibold text-white">Şikâyet kategorisi</span>
            <span className="text-accent">=</span>
            <span className="rounded-lg bg-accent px-4 py-2 font-bold text-ink">Aksiyon önceliği</span>
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div className="glass rounded-2xl border-t-2 border-danger p-5">
              <div className="text-sm font-bold text-danger">YÜKSEK RİSK + YÜKSEK DEĞER</div>
              <div className="mt-1 text-xs text-muted">+ roaming / kapsama / fatura şikâyeti</div>
              <div className="mt-3 text-xl font-bold text-white">VIP kanal + jest + teknik öncelik</div>
              <div className="mt-2 text-xs text-muted">Kasım 2025: 3.388 müşteri</div>
            </div>
            <div className="glass rounded-2xl border-t-2 border-warn p-5">
              <div className="text-sm font-bold text-warn">ORTA RİSK</div>
              <div className="mt-1 text-xs text-muted">konusuna göre iki yol</div>
              <div className="mt-3 text-xl font-bold text-white">Bot / self-servis ya da çözüm sonrası jest</div>
              <div className="mt-2 text-xs text-muted">Kasım 2025: 9.593 müşteri (4.490 bot · 5.103 jest takibi)</div>
            </div>
            <div className="glass rounded-2xl border-t-2 border-accent p-5">
              <div className="text-sm font-bold text-accent">DÜŞÜK RİSK</div>
              <div className="mt-1 text-xs text-muted">risk &lt; %7</div>
              <div className="mt-3 text-xl font-bold text-white">Standart çözüm akışı</div>
              <div className="mt-2 text-xs text-muted">Kasım 2025: 65.650 müşteri</div>
            </div>
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 10 COPILOT DEMO ----
  {
    section: 'DEMO',
    element: (
      <Slide section="DEMO" title="Agent Copilot" takeaway="Temsilci daha telefonu açmadan ne yapacağını biliyor.">
        <CopilotDemo />
      </Slide>
    ),
  },

  // ---- 11 RAG NEDEN DEGERLI ----
  {
    section: 'DEMO',
    element: (
      <Slide
        section="DEMO"
        title="Anlam Araması Neden Değerli?"
        takeaway="Gerçek müşteriler şablonla yazmaz — semantik arama farkı orada açar."
        details={<p>precision@1: doğru çözüm dokümanını ilk sırada getirme oranı. Test: 117 gerçekçi parafraz (LLM üretimi; üreten model ile sınanan sistem ayrı). Kanıt: <img src="/figs/13_retrieval.png" alt="retrieval" className="mt-2 max-h-56 rounded" /></p>}
      >
        <ChartCard title="Doğru dokümanı ilk sırada bulma oranı (precision@1)" insight="Şablonda herkes kusursuz; gerçekçi dilde anlam araması +27 puan önde.">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={retrieval} margin={{ top: 24, right: 20, bottom: 0, left: 0 }} barGap={8}>
              <CartesianGrid stroke={GRID} vertical={false} />
              <XAxis dataKey="set" tick={{ ...AXIS, fontSize: 14 }} axisLine={false} tickLine={false} />
              <YAxis tick={AXIS} axisLine={false} tickLine={false} tickFormatter={(v) => `%${v}`} domain={[0, 110]} />
              <Tooltip {...TIP} formatter={(v: number, n: string) => [`%${v}`, n]} />
              <Legend wrapperStyle={{ color: '#94A3B8', fontSize: 13 }} />
              <Bar dataKey="tfidf" name="Kelime eşleştirme (TF-IDF)" fill="#64748B" radius={[6, 6, 0, 0]}>
                <LabelList dataKey="tfidf" position="top" formatter={(v: number) => `%${v.toFixed(1)}`} fill="#94A3B8" fontSize={12} />
              </Bar>
              <Bar dataKey="bge" name="Anlam araması (embedding)" fill="#22D3EE" radius={[6, 6, 0, 0]}>
                <LabelList dataKey="bge" position="top" formatter={(v: number) => `%${v.toFixed(1)}`} fill="#22D3EE" fontSize={12} />
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </Slide>
    ),
  },

  // ---- 12 BOT EKONOMISI ----
  {
    section: 'AKSİYON',
    element: (
      <Slide
        section="AKSİYON"
        title="Self-Servis Bot Ekonomisi"
        takeaway="Aynı bilgi motoru hem temsilciyi güçlendirir hem çağrı maliyetini azaltır."
      >
        <div className="grid h-full grid-cols-[1.3fr_1fr] gap-5">
          <div className="flex flex-col gap-3">
            {deflection.buckets.map((b) => (
              <div key={b.name} className="glass flex items-center gap-4 rounded-xl p-4">
                <div className="w-44 shrink-0">
                  <div className="text-sm font-bold text-white">{b.name}</div>
                  <div className="text-xs text-muted">{b.desc}</div>
                </div>
                <div className="h-7 flex-1 rounded-full bg-panel">
                  <div
                    className="flex h-full items-center rounded-full pl-3 text-xs font-bold text-ink"
                    style={{ width: `${b.pct}%`, minWidth: '110px', background: b.color }}
                  >
                    {b.monthly.toLocaleString('tr-TR')}/ay
                  </div>
                </div>
                <div className="w-24 shrink-0 text-right text-sm font-semibold" style={{ color: b.color }}>
                  saptırma %{b.defl}
                </div>
              </div>
            ))}
            <p className="mt-1 text-sm text-muted">2025 ortalaması: ayda {deflection.totalMonthly.toLocaleString('tr-TR')} canlı görüşme — müşteri başına sektör normunun ~10 katı.</p>
          </div>
          <div className="flex flex-col justify-center gap-4">
            <KpiCard value="12.566" label="görüşme/ay temsilciye düşmeden çözülür" accent />
            <KpiCard value="%29" label="toplam saptırma (deflection)" />
            <div className="glass rounded-2xl p-4">
              <div className="mb-2 text-xs font-semibold tracking-wider text-muted">YILLIK TASARRUF SENARYOLARI</div>
              <div className="flex justify-between">
                {deflection.savings.map((s) => (
                  <div key={s.cost} className="text-center">
                    <div className="text-2xl font-extrabold text-accent">{s.yearly.toLocaleString('tr-TR')}M</div>
                    <div className="text-[11px] text-muted">maliyet {s.cost} birim/görüşme</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 13 YAPMADIKLARIMIZ ----
  {
    section: 'GÜVEN',
    element: (
      <Slide
        section="GÜVEN"
        title="Teknik Olarak Yapılabilir Olan Her Şeyi Yapmadık"
        takeaway="İş değeri üretmeyen teknik çözümleri ölçtük ve bilinçli olarak eledik."
      >
        <div className="grid h-full grid-cols-3 content-center gap-4">
          {traps.map((t) => (
            <TrapCard key={t.title} {...t} />
          ))}
          <div className="glass flex items-center justify-center rounded-xl border border-accent/30 p-5 text-center">
            <p className="text-sm leading-relaxed text-accent">
              Her &ldquo;yapmadık&rdquo; kararı bir istatistiksel teste dayanıyor — tahmine değil.
            </p>
          </div>
        </div>
      </Slide>
    ),
  },

  // ---- 14 MIMARI ----
  {
    section: 'ÇÖZÜM',
    element: (
      <Slide
        section="ÇÖZÜM"
        title="Çözüm Mimarisi"
        takeaway="Üç motor, iki ekran, tek hedef: müşteriyi tutmak."
      >
        <ArchitectureDiagram />
      </Slide>
    ),
  },

  // ---- 15 IS ETKISI ----
  {
    section: 'ETKİ',
    element: (
      <Slide
        section="ETKİ"
        title="İş Etkisi"
        takeaway="Sonraki adım: model listesi üzerinde sahada A/B testi — jest etkisi (%22) gözlemsel, nedensel değil."
      >
        <div className="flex h-full flex-col justify-center gap-5">
          <div className="grid grid-cols-3 gap-4">
            <div className="glass rounded-2xl p-5">
              <div className="text-sm font-bold text-accent">GELİR KORUMA</div>
              <div className="mt-2 text-3xl font-extrabold text-white">%44,6</div>
              <p className="mt-1 text-sm text-muted">En riskli %10 aranarak gidenlerin yarıya yakını önceden yakalanıyor.</p>
            </div>
            <div className="glass rounded-2xl p-5">
              <div className="text-sm font-bold text-accent">MALİYET AZALTMA</div>
              <div className="mt-2 text-3xl font-extrabold text-white">%29</div>
              <p className="mt-1 text-sm text-muted">Görüşmelerin üçte biri bota saptırılıyor: yılda 1,5–3,8M birim.</p>
            </div>
            <div className="glass rounded-2xl p-5">
              <div className="text-sm font-bold text-accent">HİZMET KALİTESİ</div>
              <div className="mt-2 text-3xl font-extrabold text-white">3/3</div>
              <p className="mt-1 text-sm text-muted">Doğru doküman ilk denemede; her temsilci aynı standart yanıtı verir.</p>
            </div>
          </div>
          <RoiCalculator />
        </div>
      </Slide>
    ),
  },

  // ---- 16 FINAL ----
  {
    section: '',
    element: (
      <div className="flex h-full flex-col items-center justify-center px-16 text-center">
        <h1 className="max-w-5xl text-[44px] font-extrabold leading-snug">
          Bundlekom artık şikâyetleri sadece kaydetmiyor;{' '}
          <span className="text-accent">müşteri kaybını önleyen aksiyona dönüştürüyor.</span>
        </h1>
        <div className="mt-12 grid w-full max-w-4xl grid-cols-4 gap-4">
          <KpiCard value="%61" label="problem keşfi: müşteri kaybı" />
          <KpiCard value="%44,6" label="risk yakalama" accent />
          <KpiCard value="%29" label="çağrı saptırma" accent />
          <KpiCard value="1,5–3,8M" label="potansiyel yıllık tasarruf" />
        </div>
        <p className="mt-10 text-sm text-muted">Teşekkürler · Sorular için hazırız</p>
      </div>
    ),
  },
];
