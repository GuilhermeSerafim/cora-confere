"use client";

import * as React from "react";
import { AirplaneWindowGallery } from "@/components/ui/airplane-window-gallery";
import type { WindowItem } from "@/components/ui/airplane-window-gallery";

const settings = {
  windows: 2,
  autoplay: true,
  interval: 2100,
  drift: 18,
  shadeDuration: 400,
};

const VIEWS = [
  { id: "photo-1523632117739-12cc7fa95ad0", title: "Atol de Malé do Sul", location: "Maldivas", caption: "Um banco de areia contorna as águas turquesa." },
  { id: "photo-1636110330362-6f04cde3f1e4", title: "Monte Fuji", location: "Japão", caption: "O cume emerge acima das nuvens." },
  { id: "photo-1615551043360-33de8b5f410c", title: "Grand Canyon", location: "Estados Unidos", caption: "Um rio serpenteia entre camadas de rocha vermelha." },
  { id: "photo-1681407979901-566ba5099a0e", title: "Alpes suíços", location: "Suíça", caption: "Picos nevados vistos da altitude de cruzeiro." },
  { id: "photo-1489516408517-0c0a15662682", title: "Dubai", location: "Emirados Árabes Unidos", caption: "A ilha em forma de palmeira vista do alto." },
  { id: "photo-1552561618-4fe029f7858a", title: "Rios glaciais", location: "Islândia", caption: "Canais de degelo se entrelaçam no vale." },
  { id: "photo-1789758612733-756075c4fb4c", title: "Grande Barreira de Corais", location: "Austrália", caption: "Recifes de coral pontilham as águas azuis." },
  { id: "photo-1523374228107-6e44bd2b524e", title: "Nova York", location: "Estados Unidos", caption: "A cidade se ilumina ao anoitecer." },
];

const ITEMS: WindowItem[] = VIEWS.map(({ id, title, location, caption }) => ({
  src: `/janelas/${id}.webp`,
  alt: `${title}, ${location}`,
  title,
  location,
  caption,
}));

export function GaleriaCora() {
  const s = settings;
  const sectionRef = React.useRef<HTMLElement>(null);
  const [inView, setInView] = React.useState(false);
  const [revealed, setRevealed] = React.useState(false);
  React.useEffect(() => {
    if (!sectionRef.current) return;
    const observer = new IntersectionObserver(([entry]) => {
      const visible = entry.intersectionRatio >= 0.25;
      setInView(visible);
      if (visible) setRevealed(true);
    }, { threshold: 0.25 });
    observer.observe(sectionRef.current);
    return () => observer.disconnect();
  }, []);
  const [activeWindow, setActiveWindow] = React.useState(null as number | null);
  const [reduced, setReduced] = React.useState(true);
  const [tourStopped, setTourStopped] = React.useState(false);
  const [step, setStep] = React.useState("reveal");
  const stopTour = () => setTourStopped(true);

  React.useEffect(() => {
    const media = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setReduced(media.matches);
    update();
    media.addEventListener("change", update);
    return () => media.removeEventListener("change", update);
  }, []);

  React.useEffect(() => {
    if (!inView || !s.autoplay || reduced || tourStopped) return;
    const change = window.setTimeout(() => setStep("change"), s.interval);
    // Let the first replacement shade finish lifting before looking through that window.
    const lookAt = s.interval + s.shadeDuration * 2 + 200;
    const look = window.setTimeout(() => { setActiveWindow(0); setStep("lookout"); }, lookAt);
    // 650ms to fly out, then 2.4 seconds outside before the 480ms return.
    const back = window.setTimeout(() => { setActiveWindow(null); setStep("returned"); }, lookAt + 650 + 2000);
    return () => { window.clearTimeout(change); window.clearTimeout(look); window.clearTimeout(back); };
  }, [inView, s.autoplay, s.interval, s.shadeDuration, reduced, tourStopped]);

  return (
    <section id="galeria" ref={sectionRef} aria-labelledby="gallery-heading"
      data-airplane-demo
      data-tour={inView && s.autoplay && !reduced && !tourStopped}
      onPointerDownCapture={stopTour}
      onKeyDownCapture={stopTour}
      onFocusCapture={(event) => { if ((event.target as HTMLElement).matches("button, a")) stopTour(); }}
      className="flex min-h-svh w-full flex-col items-center justify-center gap-4 bg-background px-5 py-5 text-foreground"
    >
      <header className="text-center">
        <p className="mb-1 text-[10px] font-medium uppercase tracking-[.22em] text-muted-foreground">O assento da janela</p>
        <h2 id="gallery-heading" className="text-[24px] font-semibold tracking-tight">O mundo pela janela</h2>
        <p className="mt-1.5 text-xs text-muted-foreground">Levante a persiana. Explore a paisagem. Volte ao seu assento.</p>
      </header>
      <AirplaneWindowGallery
        items={ITEMS}
        reveal={revealed}
        windows={s.windows}
        autoplay={inView && s.autoplay}
        interval={s.interval}
        drift={s.drift}
        shadeDuration={s.shadeDuration}
        activeWindow={activeWindow}
        onActiveWindowChange={setActiveWindow}
        className="max-w-[640px]"
      />
      <p data-tour-caption className="text-center text-[11px] text-muted-foreground">{activeWindow !== null ? "Toque na paisagem ou pressione Esc para voltar." : step === "change" && !tourStopped ? "Um novo destino na mesma janela." : step === "returned" ? "De volta à cabine. Escolha outra janela." : "Escolha uma janela para ver a paisagem."}</p>
    </section>
  );
}
