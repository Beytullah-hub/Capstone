import { ReactNode } from 'react';

type Props = {
  title: string;
  children: ReactNode;
  insight?: string;
  className?: string;
};

export default function ChartCard({ title, children, insight, className = '' }: Props) {
  return (
    <div className={`glass flex h-full flex-col rounded-2xl p-5 ${className}`}>
      <h3 className="mb-2 text-base font-semibold text-white/90">{title}</h3>
      <div className="min-h-0 flex-1">{children}</div>
      {insight && (
        <p className="mt-3 border-t border-white/10 pt-2 text-sm font-medium text-accent">→ {insight}</p>
      )}
    </div>
  );
}
