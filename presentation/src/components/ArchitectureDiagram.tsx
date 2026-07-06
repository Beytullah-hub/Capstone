// Basit is mimarisi: 5 kutu, soru cumleleriyle. Teknoloji adi yok.
const box = 'glass rounded-xl px-5 py-4 text-center';

function Node({ title, q, accent }: { title: string; q: string; accent?: boolean }) {
  return (
    <div className={`${box} ${accent ? 'ring-1 ring-accent/50' : ''}`}>
      <div className={`text-base font-bold ${accent ? 'text-accent' : 'text-white'}`}>{title}</div>
      <div className="mt-1 text-xs text-muted">{q}</div>
    </div>
  );
}

const Arrow = () => (
  <div className="flex items-center justify-center text-2xl text-accent/70">→</div>
);

export default function ArchitectureDiagram() {
  return (
    <div className="flex h-full flex-col items-center justify-center gap-8">
      <div className="grid grid-cols-[1fr_auto_1fr_auto_1fr_auto_1fr] items-center gap-3">
        <Node title="Veri" q="fatura · kullanım · görüşmeler" />
        <Arrow />
        <Node title="Risk Engine" q="Kim gidecek?" accent />
        <Arrow />
        <Node title="Knowledge Engine" q="Hangi çözüm?" accent />
        <Arrow />
        <Node title="Action Engine" q="Kime hangi aksiyon?" accent />
      </div>
      <div className="flex items-center gap-6 text-accent/70">
        <span className="text-2xl">↙</span>
        <span className="text-2xl">↘</span>
      </div>
      <div className="grid grid-cols-2 gap-16">
        <Node title="Temsilci Ekranı (Copilot)" q="risk + doküman + jest önerisi tek ekranda" />
        <Node title="Müşteri Ekranı (Self-servis)" q="rutin işler temsilciye düşmeden çözülür" />
      </div>
    </div>
  );
}
