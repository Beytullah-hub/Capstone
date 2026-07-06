export default function SectionLabel({ text }: { text: string }) {
  return (
    <div className="flex items-center gap-2">
      <span className="h-2 w-2 rounded-full bg-accent" />
      <span className="text-xs font-semibold tracking-[0.25em] text-muted uppercase">{text}</span>
    </div>
  );
}
