import React from "react";
import { Easing, Img, interpolate, spring } from "remotion";
import { resolveAssetSrc } from "./media";
import { clamp, type FrameLike, resolveFrame, resolveSec, type SecLike, useLook, useProg, useSec } from "./world";

// ---------- Typewriter Redaction Label ----------
export const TypeLabel: React.FC<{
  text: string;
  t: SecLike;
  frame?: FrameLike;
  cps?: number;
  size?: number;
  x?: number;
  y?: number;
  style?: React.CSSProperties;
  bar?: boolean;
  accent?: boolean;
}> = ({ text, t, frame, cps = 22, size = 26, x, y, style, bar = true, accent = false }) => {
  const look = useLook();
  const { f: curF, fps } = useSec();
  const s = resolveFrame(frame, curF) / fps;
  const t0 = resolveSec(t, 0);
  if (s < t0) return null;
  const n = Math.min(text.length, Math.floor((s - t0) * cps) + 1);
  const done = n >= text.length;
  const cur = !done || s - t0 - text.length / cps < 0.6 ? (Math.floor(s * 4) % 2 === 0 || !done ? "_" : " ") : "";

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        fontFamily: look.fonts.mono,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: "0.08em",
        color: accent ? "#ffffff" : bar ? look.colors.tapeText : look.colors.title,
        background: accent ? look.colors.accent : bar ? look.colors.tape : "transparent",
        padding: bar || accent ? `${Math.round(size * 0.2)}px ${Math.round(size * 0.45)}px` : 0,
        whiteSpace: "pre",
        lineHeight: 1.18,
        boxShadow: bar || accent ? "0 4px 12px rgba(0,0,0,0.45)" : undefined,
        ...style,
      }}
    >
      {text.slice(0, n)}
      <span>{cur}</span>
    </div>
  );
};

// ---------- Rubber Slam Stamp ----------
export const Stamp: React.FC<{
  text: string;
  t: SecLike;
  frame?: FrameLike;
  x: number;
  y: number;
  rot?: number;
  size?: number;
}> = ({ text, t, frame, x, y, rot = -8, size = 60 }) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  if (f < fr(t0)) return null;
  const p = spring({ frame: f - fr(t0), fps, config: { damping: 14, stiffness: 420, mass: 0.5 } });
  const sc = interpolate(p, [0, 1], [2.2, 1]);
  const op = interpolate(p, [0, 0.4], [0, 0.94], clamp);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        transform: `translate(-50%, -50%) rotate(${rot}deg) scale(${sc.toFixed(3)})`,
        opacity: op,
        border: `6px solid ${look.colors.accent}`,
        outline: `2px solid ${look.colors.accent}`,
        outlineOffset: 5,
        color: look.colors.accent,
        fontFamily: look.fonts.mono,
        fontWeight: 700,
        fontSize: size,
        letterSpacing: "0.12em",
        padding: "6px 22px",
        whiteSpace: "nowrap",
        backgroundColor: "rgba(255,255,255,0.06)",
      }}
    >
      {text}
    </div>
  );
};

export const TypewriterStamp: React.FC<{
  kicker?: string;
  headline: string;
  stampText?: string;
  t: SecLike;
  stampT?: SecLike;
  frame?: FrameLike;
  x: number;
  y: number;
}> = ({ kicker, headline, stampText, t, stampT, frame, x, y }) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  const stampSec = stampT !== undefined ? resolveSec(stampT, t0 + 0.75) : t0 + 0.75;
  if (f < fr(t0)) return null;
  const sp = spring({ frame: f - fr(t0), fps, config: look.motion.snappySpring });

  return (
    <div
      style={{
        position: "absolute",
        left: x - 520,
        top: y - 180,
        width: 1040,
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        textAlign: "center",
        gap: 20,
        opacity: Math.min(1, sp * 2),
        transform: `translateY(${interpolate(sp, [0, 1], [28, 0]).toFixed(1)}px)`,
      }}
    >
      {kicker && (
        <div style={{ position: "relative", height: 46, width: "100%", display: "flex", justifyContent: "center" }}>
          <TypeLabel text={kicker} t={t0} frame={f} cps={24} size={24} accent style={{ position: "relative" }} />
        </div>
      )}
      <div
        style={{
          fontFamily: look.fonts.display,
          fontSize: 76,
          fontWeight: 800,
          lineHeight: 1.08,
          color: look.colors.title,
          textShadow: `0 12px 36px ${look.colors.shadowColor}`,
        }}
      >
        {headline}
      </div>
      {stampText && (
        <div style={{ position: "relative", height: 84, width: "100%" }}>
          <Stamp text={stampText} t={stampSec} frame={f} x={520} y={42} size={46} />
        </div>
      )}
    </div>
  );
};

// ---------- Red Pen Path & Wobbly Ellipse ----------
export const wobblyEllipse = (cx: number, cy: number, rx: number, ry: number, seed = 1) => {
  const pts: string[] = [];
  const N = 60;
  for (let i = 0; i <= N; i++) {
    const a = -2.2 + (i / N) * Math.PI * 2.12;
    const w = 1 + 0.035 * Math.sin(a * 3 + seed) + 0.02 * Math.sin(a * 7 + seed * 2);
    const drift = 1 + (i / N) * 0.05;
    pts.push(`${(cx + Math.cos(a) * rx * w * drift).toFixed(1)},${(cy + Math.sin(a) * ry * w).toFixed(1)}`);
  }
  return "M" + pts.join("L");
};

export const PenPath: React.FC<{
  d: string;
  t: SecLike;
  dur?: number;
  width?: number;
  color?: string;
}> = ({ d, t, dur = 0.5, width = 5, color }) => {
  const look = useLook();
  const p = useProg(t, dur, Easing.inOut(Easing.quad));
  if (p <= 0) return null;
  const stroke = color || look.colors.accent;
  return (
    <path
      d={d}
      pathLength={1}
      strokeDasharray="1 1"
      strokeDashoffset={1 - p}
      fill="none"
      stroke={stroke}
      strokeWidth={width}
      strokeLinecap="round"
      strokeLinejoin="round"
    />
  );
};

// ---------- Evidence Board Red String Line ----------
export const StringLine: React.FC<{
  a: [number, number];
  b: [number, number];
  t: SecLike;
  dur?: number;
  sag?: number;
}> = ({ a, b, t, dur = 0.45, sag = 70 }) => {
  const look = useLook();
  const t0 = resolveSec(t, 0);
  const p = useProg(t0, dur, Easing.out(Easing.cubic));
  const { s } = useSec();
  if (p <= 0) return null;
  const sway = Math.sin((s - t0) * 7) * 10 * interpolate(s, [t0 + dur, t0 + dur + 0.9], [1, 0], clamp);
  const c: [number, number] = [(a[0] + b[0]) / 2, Math.max(a[1], b[1]) + sag + sway];
  const d = `M${a[0]},${a[1]} Q${c[0]},${c[1]} ${b[0]},${b[1]}`;
  return (
    <g>
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={4} transform="translate(3,6)" />
      <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} fill="none" stroke={look.colors.accent} strokeWidth={3.4} />
    </g>
  );
};

export const RedStringBoard: React.FC<{
  links: { a: [number, number]; b: [number, number]; t: SecLike; sag?: number }[];
  w?: number;
  h?: number;
}> = ({ links, w = 6400, h = 4200 }) => (
  <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0, overflow: "visible", pointerEvents: "none" }}>
    {links.map((lk, idx) => (
      <StringLine key={idx} a={lk.a} b={lk.b} t={lk.t} sag={lk.sag ?? 65} />
    ))}
  </svg>
);

// ---------- Document / Newspaper Highlight Zoom Card ----------
export const DocumentHighlight: React.FC<{
  src?: string;
  title?: string;
  excerpt: string;
  highlightPhrase?: string;
  marginNote?: string;
  sourceLabel?: string;
  x: number;
  y: number;
  w?: number;
  t: SecLike;
  frame?: FrameLike;
  dur?: number;
  rot?: number;
}> = ({
  src,
  title,
  excerpt,
  highlightPhrase,
  marginNote,
  sourceLabel,
  x,
  y,
  w = 980,
  t,
  frame,
  dur = 2.0,
  rot = -1.2,
}) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  const hi = useProg(t0 + 0.35, Math.min(1.1, dur * 0.5));
  if (f < fr(t0)) return null;
  const sp = spring({ frame: f - fr(t0), fps, config: look.motion.printSpring });

  const idx = highlightPhrase ? excerpt.toLowerCase().indexOf(highlightPhrase.toLowerCase()) : -1;
  const before = idx >= 0 ? excerpt.slice(0, idx) : excerpt;
  const match = idx >= 0 ? excerpt.slice(idx, idx + highlightPhrase!.length) : "";
  const after = idx >= 0 ? excerpt.slice(idx + highlightPhrase!.length) : "";

  return (
    <div
      style={{
        position: "absolute",
        left: x - w / 2,
        top: y - 240,
        width: w,
        padding: "42px 48px",
        boxSizing: "border-box",
        backgroundColor: look.colors.paper,
        color: look.colors.ink,
        borderRadius: look.shape.cornerRadius + 2,
        boxShadow: `0 28px 68px ${look.colors.shadowColor}`,
        borderLeft: `8px solid ${look.colors.accent}`,
        transform: `rotate(${rot}deg) translateY(${interpolate(sp, [0, 1], [60, 0]).toFixed(1)}px) scale(${interpolate(sp, [0, 1], [0.94, 1]).toFixed(4)})`,
        opacity: Math.min(1, sp * 2.2),
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 24, marginBottom: 18 }}>
        {title && (
          <div style={{ fontFamily: look.fonts.mono, fontSize: 22, fontWeight: 700, letterSpacing: "0.12em", textTransform: "uppercase", color: look.colors.accent }}>
            {title}
          </div>
        )}
        {marginNote && (
          <div style={{ fontFamily: look.fonts.mono, fontSize: 20, fontWeight: 700, backgroundColor: look.colors.tape, color: look.colors.tapeText, padding: "4px 12px" }}>
            {marginNote}
          </div>
        )}
      </div>

      <div style={{ display: "flex", gap: 28, alignItems: "center" }}>
        {src && (
          <Img
            src={resolveAssetSrc(src)}
            style={{ width: 220, height: 220, objectFit: "cover", border: `3px solid ${look.colors.paperEdge}`, flexShrink: 0, filter: look.lighting.gradeFilter }}
          />
        )}
        <div style={{ fontFamily: look.fonts.display, fontSize: 34, fontWeight: 700, lineHeight: 1.38 }}>
          {before}
          {match && (
            <span style={{ position: "relative", display: "inline", padding: "2px 6px", color: "#ffffff" }}>
              <span
                style={{
                  position: "absolute",
                  left: 0,
                  top: 2,
                  bottom: 2,
                  width: `${(hi * 100).toFixed(1)}%`,
                  backgroundColor: look.colors.accent,
                  zIndex: 0,
                }}
              />
              <span style={{ position: "relative", zIndex: 1 }}>{match}</span>
            </span>
          )}
          {after}
        </div>
      </div>

      {sourceLabel && (
        <div style={{ marginTop: 18, paddingTop: 12, borderTop: `1.5px solid ${look.colors.inkSoft}`, fontFamily: look.fonts.mono, fontSize: 20, color: look.colors.inkSoft }}>
          {sourceLabel}
        </div>
      )}
    </div>
  );
};

// ---------- Rolling Tabular Number & Metric Callout ----------
export const Roll: React.FC<{ from: number; to: number; t: SecLike; t2: SecLike }> = ({
  from,
  to,
  t,
  t2,
}) => {
  const { s } = useSec();
  const tStart = resolveSec(t, 0);
  const tEnd = resolveSec(t2, tStart + 1);
  const v = Math.round(interpolate(s, [tStart, tEnd], [from, to], { ...clamp, easing: Easing.out(Easing.quad) }));
  const land = interpolate(s, [tEnd, tEnd + 0.22], [1.08, 1], clamp);
  return <span style={{ display: "inline-block", transform: `scale(${s >= tEnd ? land.toFixed(3) : 1})` }}>{v.toLocaleString("en-US")}</span>;
};

export const MetricCallout: React.FC<{
  from?: number;
  to: number;
  unit?: string;
  label: string;
  sublabel?: string;
  x: number;
  y: number;
  t: SecLike;
  frame?: FrameLike;
  dur?: number;
}> = ({ from = 0, to, unit = "", label, sublabel, x, y, t, frame, dur = 1.2 }) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  if (f < fr(t0)) return null;
  const sp = spring({ frame: f - fr(t0), fps, config: look.motion.snappySpring });

  return (
    <div
      style={{
        position: "absolute",
        left: x - 440,
        top: y - 160,
        width: 880,
        padding: "36px 44px",
        backgroundColor: look.colors.paper,
        color: look.colors.ink,
        borderRadius: look.shape.cornerRadius + 4,
        borderTop: `6px solid ${look.colors.accent}`,
        boxShadow: `0 24px 60px ${look.colors.shadowColor}`,
        opacity: Math.min(1, sp * 2),
        transform: `translateY(${interpolate(sp, [0, 1], [34, 0]).toFixed(1)}px)`,
      }}
    >
      <div style={{ fontFamily: look.fonts.mono, fontSize: 21, fontWeight: 700, letterSpacing: "0.14em", textTransform: "uppercase", color: look.colors.accent, marginBottom: 14 }}>
        {label}
      </div>
      <div style={{ display: "flex", alignItems: "baseline", gap: 20, flexWrap: "wrap" }}>
        <span style={{ fontFamily: look.fonts.mono, fontSize: 108, fontWeight: 900, lineHeight: 1.0, fontVariantNumeric: "tabular-nums", color: look.colors.ink }}>
          <Roll from={from} to={to} t={t0} t2={t0 + dur} />
        </span>
        {unit && (
          <span style={{ fontFamily: look.fonts.display, fontSize: 42, fontWeight: 800, color: look.colors.inkSoft }}>
            {unit}
          </span>
        )}
      </div>
      {sublabel && (
        <div style={{ marginTop: 14, fontFamily: look.fonts.body, fontSize: 26, fontWeight: 600, color: look.colors.inkSoft }}>
          {sublabel}
        </div>
      )}
    </div>
  );
};

// ---------- Horizontal World-Space Timeline Track ----------
export const TimelineTrack: React.FC<{
  events: { date: string; label: string; t: SecLike }[];
  x: number;
  y: number;
  w?: number;
  t: SecLike;
  frame?: FrameLike;
}> = ({ events, x, y, w = 1360, t, frame }) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  const items = events.slice(0, 5);
  const trackP = useProg(t0, Math.max(0.8, items.length * 0.45));
  if (f < fr(t0)) return null;

  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - 170, width: w }}>
      <div style={{ width: "100%", height: 6, backgroundColor: look.colors.inkSoft, borderRadius: 4, overflow: "hidden", marginBottom: 34 }}>
        <div style={{ width: `${(trackP * 100).toFixed(1)}%`, height: "100%", backgroundColor: look.colors.accent }} />
      </div>
      <div style={{ display: "grid", gridTemplateColumns: `repeat(${Math.max(1, items.length)}, minmax(0, 1fr))`, gap: 22 }}>
        {items.map((ev, i) => {
          const evT = resolveSec(ev.t, t0);
          const sp = f >= fr(evT) ? spring({ frame: f - fr(evT), fps, config: look.motion.snappySpring }) : 0;
          return (
            <div
              key={i}
              style={{
                backgroundColor: look.colors.paper,
                color: look.colors.ink,
                padding: "22px 24px",
                borderRadius: look.shape.cornerRadius + 2,
                borderLeft: `6px solid ${i === items.length - 1 ? look.colors.accent : look.colors.accentSecondary}`,
                boxShadow: `0 16px 38px ${look.colors.shadowColor}`,
                opacity: Math.min(1, sp * 2),
                transform: `translateY(${interpolate(sp, [0, 1], [28, 0]).toFixed(1)}px)`,
              }}
            >
              <div style={{ fontFamily: look.fonts.mono, fontSize: 30, fontWeight: 800, color: look.colors.accent, marginBottom: 8 }}>
                {ev.date}
              </div>
              <div style={{ fontFamily: look.fonts.body, fontSize: 26, fontWeight: 700, lineHeight: 1.28 }}>
                {ev.label}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
