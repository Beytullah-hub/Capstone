export default function ProgressBar({ index, total }: { index: number; total: number }) {
  return (
    <div className="absolute bottom-0 left-0 right-0 flex items-center gap-4 px-8 pb-3">
      <div className="h-[3px] flex-1 rounded bg-panel">
        <div
          className="h-full rounded bg-accent transition-all duration-300"
          style={{ width: `${((index + 1) / total) * 100}%` }}
        />
      </div>
      <span className="text-xs tabular-nums text-muted">
        {index + 1} / {total}
      </span>
    </div>
  );
}
