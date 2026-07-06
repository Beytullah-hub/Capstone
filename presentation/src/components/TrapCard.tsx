type Props = {
  title: string;
  evidence: string;
  tag: string;
};

export default function TrapCard({ title, evidence, tag }: Props) {
  return (
    <div className="glass rounded-xl border border-danger/20 p-5">
      <div className="mb-2 flex items-center justify-between gap-2">
        <span className="text-lg font-bold text-white/80 line-through decoration-danger/70 decoration-2">
          {title}
        </span>
        <span className="shrink-0 rounded-full bg-danger/15 px-2.5 py-0.5 text-[11px] font-semibold text-danger">
          {tag}
        </span>
      </div>
      <p className="text-sm leading-relaxed text-muted">{evidence}</p>
    </div>
  );
}
