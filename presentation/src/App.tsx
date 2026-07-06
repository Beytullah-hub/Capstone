import { useCallback, useEffect, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { slides } from './data/slides';
import ProgressBar from './components/ProgressBar';

// 16:9 sahne (1280x720 tasarim) — pencereye sigacak sekilde olceklenir.
const W = 1280;
const H = 720;

export default function App() {
  const [i, setI] = useState(0);
  const [scale, setScale] = useState(1);

  const go = useCallback((d: number) => {
    setI((x) => Math.max(0, Math.min(slides.length - 1, x + d)));
  }, []);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      // Yazi alanlarinda (demo textarea vb.) klavye navigasyonu devre disi
      const t = e.target as HTMLElement;
      if (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable) return;
      if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') go(1);
      if (e.key === 'ArrowLeft' || e.key === 'PageUp') go(-1);
      if (e.key === 'Home') setI(0);
      if (e.key === 'End') setI(slides.length - 1);
      if (e.key.toLowerCase() === 'f') {
        if (document.fullscreenElement) document.exitFullscreen();
        else document.documentElement.requestFullscreen();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [go]);

  useEffect(() => {
    const onResize = () =>
      setScale(Math.min(window.innerWidth / W, window.innerHeight / H));
    onResize();
    window.addEventListener('resize', onResize);
    // Emule edilmis viewport degisiklikleri her zaman 'resize' tetiklemiyor;
    // belge boyutunu da gozle.
    const ro = new ResizeObserver(onResize);
    ro.observe(document.documentElement);
    return () => {
      window.removeEventListener('resize', onResize);
      ro.disconnect();
    };
  }, []);

  return (
    <div className="flex h-full items-center justify-center bg-ink">
      {/* kenar tiklama bolgeleri */}
      <div className="absolute left-0 top-0 z-20 h-full w-[8%] cursor-w-resize" onClick={() => go(-1)} />
      <div className="absolute right-0 top-0 z-20 h-full w-[8%] cursor-e-resize" onClick={() => go(1)} />

      <div
        className="relative shrink-0 overflow-hidden"
        style={{ width: W, height: H, transform: `scale(${scale})`, transformOrigin: 'center' }}
      >
        {/* arka plan isiltisi */}
        <div
          className="pointer-events-none absolute inset-0"
          style={{
            background:
              'radial-gradient(1000px 500px at 75% -10%, rgba(34,211,238,0.08), transparent 60%), radial-gradient(800px 400px at 10% 110%, rgba(59,130,246,0.07), transparent 60%)',
          }}
        />
        <AnimatePresence mode="wait">
          <motion.div
            key={i}
            className="absolute inset-0"
            initial={{ opacity: 0, x: 8 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -8 }}
            transition={{ duration: 0.25, ease: 'easeOut' }}
          >
            {slides[i].element}
          </motion.div>
        </AnimatePresence>
        <ProgressBar index={i} total={slides.length} />
      </div>
    </div>
  );
}
