type Props = {
  icon?: string;
  title: string;
  text: string;
  tone?: 'accent' | 'warn' | 'neutral';
};

const tones = {
  accent: 'border-accent/40',
  warn: 'border-warn/50',
  neutral: 'border-white/10',
};

export default function InsightCard({ icon, title, text, tone = 'neutral' }: Props) {
  return (
    <div className={`glass rounded-xl border-l-4 p-4 ${tones[tone]}`}>
      <div className="mb-1 flex items-center gap-2">
        {icon && <span className="text-lg">{icon}</span>}
        <span className="text-sm font-bold text-white">{title}</span>
      </div>
      <p className="text-sm leading-relaxed text-muted">{text}</p>
    </div>
  );
}
