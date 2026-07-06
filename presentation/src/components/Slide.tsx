import { ReactNode, useState } from 'react';
import SectionLabel from './SectionLabel';

type Props = {
  section?: string;
  title?: string;
  children: ReactNode;
  takeaway?: string;
  details?: ReactNode;
};

export default function Slide({ section, title, children, takeaway, details }: Props) {
  const [open, setOpen] = useState(false);
  return (
    <div className="flex h-full w-full flex-col overflow-hidden px-16 pb-14 pt-10">
      <div className="mb-4 flex items-center justify-between">
        {section ? <SectionLabel text={section} /> : <span />}
        <span className="rounded-full border border-accent/30 bg-accent/10 px-3 py-1 text-[11px] font-semibold tracking-wider text-accent">
          BUSINESS VIEW
        </span>
      </div>
      {title && <h2 className="mb-6 text-[42px] font-bold leading-tight">{title}</h2>}
      <div className="flex min-h-0 flex-1 flex-col [&>*]:min-h-0 [&>*]:flex-1">{children}</div>
      {takeaway && (
        <div className="mt-5 flex items-center gap-3 border-l-4 border-accent pl-4">
          <p className="text-[22px] font-semibold text-white">{takeaway}</p>
        </div>
      )}
      {details && (
        <div className="mt-3">
          <button
            onClick={() => setOpen(!open)}
            className="text-xs font-medium text-muted hover:text-accent"
          >
            {open ? '▾ Teknik detayı gizle' : '▸ Teknik detay (Details)'}
          </button>
          {open && <div className="glass mt-2 rounded-lg p-4 text-sm text-muted">{details}</div>}
        </div>
      )}
    </div>
  );
}
