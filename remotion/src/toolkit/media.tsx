import React from "react";
import { Img, OffthreadVideo, interpolate, spring, staticFile } from "remotion";
import { WORLD_FEATURES } from "../data/worldGeo";
import {
  clamp,
  ease,
  type FrameLike,
  kf,
  type K,
  resolveFrame,
  resolveSec,
  type SecLike,
  useProg,
  useSec,
  useLook,
} from "./world";

export function safeImageSrc(src?: string): string {
  const clean = String(src || "").trim();
  if (!clean) return "";
  // Never pass a .json metadata file into <Img>; swap to sibling .png raster plate
  if (/\.json$/i.test(clean)) {
    return clean.replace(/\.json$/i, ".png");
  }
  return clean;
}

export function resolveAssetSrc(src: string): string {
  const clean = safeImageSrc(src);
  if (!clean) return "";
  if (clean.startsWith("data:") || clean.startsWith("/")) return clean;
  return staticFile(clean);
}

export const printBox = (w: number, aspect: number, borderRatio = 0.04) => {
  const b = w * borderRatio;
  return { b, W: w + 2 * b, H: w / Math.max(0.25, aspect) + 2.3 * b };
};

export const Pin: React.FC<{ x: number; y: number; color?: string }> = ({ x, y, color }) => {
  const look = useLook();
  const r = look.shape.pinRadius;
  const c = color || look.colors.accent;
  return (
    <div
      style={{
        position: "absolute",
        left: x - r,
        top: y - r,
        width: r * 2,
        height: r * 2,
        borderRadius: "50%",
        background: `radial-gradient(circle at 35% 35%, #ff8b80, ${c} 58%, #3f0c0f)`,
        boxShadow: "2px 4px 7px rgba(0,0,0,0.65)",
      }}
    />
  );
};

export const pinAt = (w: number, aspect: number, keys: K[], s: number): [number, number] => {
  const { b, H } = printBox(w, aspect);
  const sc = kf(keys, s, "s", 1);
  const r = (kf(keys, s, "r", 0) * Math.PI) / 180;
  const oy = (-H / 2 + b * 0.5) * sc;
  return [kf(keys, s, "x") - oy * Math.sin(r), kf(keys, s, "y") + oy * Math.cos(r)];
};

/**
 * ArchivalPrint / WPrint: physical archival photo print placed in world coordinates.
 * Drops onto the stage at t0 with spring elevation shadow and optional red pushpin.
 */
export const ArchivalPrint: React.FC<{
  src: string;
  aspect?: number;
  w: number;
  keys: K[];
  t0: SecLike;
  frame?: FrameLike;
  from?: [number, number, number];
  pin?: boolean;
  paperSrc?: string;
  caption?: string;
  children?: React.ReactNode;
}> = ({
  src,
  aspect = 1.45,
  w,
  keys,
  t0,
  frame,
  from = [0, -90, 7],
  pin = true,
  paperSrc,
  caption,
  children,
}) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const s = f / fps;
  const tStart = resolveSec(t0, 0);
  if (f < fr(tStart)) return null;

  const p = spring({ frame: f - fr(tStart), fps, config: look.motion.printSpring });
  const { b, W, H } = printBox(w, aspect, look.shape.printBorderRatio);
  const x = kf(keys, s, "x", 960) + (1 - p) * from[0];
  const y = kf(keys, s, "y", 540) + (1 - p) * from[1];
  const sc = kf(keys, s, "s", 1) * (1 + 0.24 * (1 - p));
  const r = kf(keys, s, "r", 0) + (1 - p) * from[2];
  const lift = Math.max(0, 1 - p);

  const resolvedSrc = resolveAssetSrc(src);
  const resolvedPaper = paperSrc ? resolveAssetSrc(paperSrc) : "";

  return (
    <div
      style={{
        position: "absolute",
        left: x - W / 2,
        top: y - H / 2,
        width: W,
        height: H,
        transform: `rotate(${r.toFixed(2)}deg) scale(${sc.toFixed(4)})`,
        opacity: Math.min(1, p * 2.5),
        padding: b,
        paddingBottom: b * 1.35,
        boxSizing: "border-box",
        background: look.colors.paperEdge,
        borderRadius: look.shape.cornerRadius,
        boxShadow: `0 ${(18 + 46 * lift).toFixed(0)}px ${(40 + 55 * lift).toFixed(0)}px ${look.colors.shadowColor}`,
      }}
    >
      {resolvedPaper && (
        <Img
          src={resolvedPaper}
          style={{
            position: "absolute",
            inset: 0,
            width: "100%",
            height: "100%",
            opacity: 0.45,
            mixBlendMode: "multiply",
            pointerEvents: "none",
          }}
        />
      )}
      {resolvedSrc ? (
        <Img
          src={resolvedSrc}
          style={{
            position: "relative",
            width: w,
            height: w / Math.max(0.25, aspect),
            objectFit: "cover",
            display: "block",
            filter: look.lighting.gradeFilter,
          }}
        />
      ) : (
        <div
          style={{
            position: "relative",
            width: w,
            height: w / Math.max(0.25, aspect),
            backgroundColor: look.colors.paper,
          }}
        />
      )}
      <div
        style={{
          position: "absolute",
          inset: b,
          boxShadow: "inset 0 0 38px rgba(20,14,10,0.45)",
          pointerEvents: "none",
        }}
      />
      {pin && <Pin x={W / 2} y={b * 0.5} />}
      {caption && (
        <div
          style={{
            position: "absolute",
            left: b,
            right: b,
            bottom: 6,
            fontFamily: look.fonts.mono,
            fontSize: 20,
            fontWeight: 600,
            color: look.colors.ink,
            whiteSpace: "nowrap",
            overflow: "hidden",
            textOverflow: "ellipsis",
          }}
        >
          {caption}
        </div>
      )}
      {children}
    </div>
  );
};

export const WPrint = ArchivalPrint;

/**
 * BrollVideo: cinema-graded OffthreadVideo staged in world space with slow push-in and scrim.
 */
export const BrollVideo: React.FC<{
  src: string;
  x: number;
  y: number;
  w: number;
  h?: number;
  t: SecLike;
  frame?: FrameLike;
  dur?: number;
  rot?: number;
  muted?: boolean;
  label?: string;
}> = ({ src, x, y, w, h, t, frame, dur = 6, rot = 0, muted = true, label }) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const s = f / fps;
  const t0 = resolveSec(t, 0);
  if (f < fr(t0)) return null;
  const height = h ?? Math.round((w * 9) / 16);
  const sp = spring({ frame: f - fr(t0), fps, config: look.motion.snappySpring });
  const push = interpolate(s, [t0, t0 + dur], [1.02, 1.12], clamp);

  return (
    <div
      style={{
        position: "absolute",
        left: x - w / 2,
        top: y - height / 2,
        width: w,
        height,
        transform: `rotate(${rot}deg) scale(${interpolate(sp, [0, 1], [0.94, 1]).toFixed(4)})`,
        opacity: Math.min(1, sp * 2),
        overflow: "hidden",
        borderRadius: look.shape.cornerRadius + 4,
        border: `3px solid ${look.colors.paperEdge}`,
        boxShadow: `0 28px 65px ${look.colors.shadowColor}`,
      }}
    >
      <div style={{ width: "100%", height: "100%", transform: `scale(${push.toFixed(4)})` }}>
        <OffthreadVideo
          src={resolveAssetSrc(src)}
          muted={muted}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: look.lighting.gradeFilter,
          }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: "linear-gradient(180deg, rgba(0,0,0,0.08) 0%, rgba(0,0,0,0.52) 100%)",
          pointerEvents: "none",
        }}
      />
      {label && (
        <div
          style={{
            position: "absolute",
            left: 20,
            bottom: 16,
            backgroundColor: look.colors.tape,
            color: look.colors.tapeText,
            fontFamily: look.fonts.mono,
            fontSize: 20,
            fontWeight: 700,
            letterSpacing: "0.1em",
            padding: "5px 14px",
          }}
        >
          {label}
        </div>
      )}
    </div>
  );
};

// ================= MAPS =================
export const NATION = {
  aggressor: "168,44,40",
  defender: "58,108,168",
  ally: "64,138,84",
  neutral: "196,160,70",
} as const;

export type MapData = {
  w: number;
  h: number;
  proj: { lon0: number; latTop: number; c: number; k: number };
  shapes: Record<string, string>;
};

export const mapXY = (m: MapData, lon: number, lat: number): [number, number] => [
  (lon - m.proj.lon0) * m.proj.c * m.proj.k,
  (m.proj.latTop - lat) * m.proj.k,
];

export const CountryFocus: React.FC<{ d: string; t: SecLike; rgb: string; id: string }> = ({
  d,
  t,
  rgb,
  id,
}) => {
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  const p = interpolate(s, [t0, t0 + 0.45], [0, 1], { ...clamp, easing: ease });
  if (p <= 0 || !d) return null;
  const pulse = interpolate(s, [t0, t0 + 0.35, t0 + 1.2], [0, 1, 0.55], clamp);
  return (
    <g>
      <defs>
        <filter id={`gl-${id}`} x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="12" />
        </filter>
      </defs>
      <path d={d} fillRule="evenodd" fill={`rgba(${rgb},${(0.42 * p).toFixed(3)})`} />
      <path d={d} fill="none" stroke={`rgba(${rgb},${pulse.toFixed(3)})`} strokeWidth={24} filter={`url(#gl-${id})`} />
      <path d={d} fill="none" stroke={`rgba(${rgb},${(0.95 * p).toFixed(3)})`} strokeWidth={5} strokeLinejoin="round" />
    </g>
  );
};

export const RouteLine: React.FC<{
  d: string;
  t: SecLike;
  dur: number;
  color?: string;
  width?: number;
}> = ({ d, t, dur, color, width = 7 }) => {
  const look = useLook();
  const c = color || look.colors.accent;
  const t0 = resolveSec(t, 0);
  const p = useProg(t0, dur);
  if (p <= 0) return null;
  const uid = `mask-${Math.round(t0 * 100)}`;
  return (
    <g>
      <defs>
        <mask id={uid}>
          <path d={d} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} stroke="#fff" strokeWidth={width * 3} fill="none" />
        </mask>
      </defs>
      <path d={d} fill="none" stroke={c} strokeWidth={width} strokeDasharray={`${width * 3} ${width * 2}`} strokeLinecap="round" mask={`url(#${uid})`} />
    </g>
  );
};

export const PulseMarker: React.FC<{ x: number; y: number; t: SecLike; r?: number; label?: string }> = ({
  x,
  y,
  t,
  r = 14,
  label,
}) => {
  const look = useLook();
  const { s } = useSec();
  const t0 = resolveSec(t, 0);
  if (s < t0) return null;
  const ph = ((s - t0) % 1.2) / 1.2;
  const pop = interpolate(s, [t0, t0 + 0.25], [0, 1], clamp);
  return (
    <g transform={`translate(${x},${y})`}>
      <circle r={r * (1 + ph * 3)} fill="none" stroke={look.colors.accent} strokeWidth={4} opacity={(1 - ph) * pop} />
      <circle r={r * pop} fill={look.colors.accent} stroke={look.colors.paperEdge} strokeWidth={3} />
      {label && (
        <text x={24} y={8} fill={look.colors.ink} fontFamily={look.fonts.mono} fontSize={28} fontWeight={700} opacity={pop}>
          {label}
        </text>
      )}
    </g>
  );
};

export const MapText: React.FC<{ x: number; y: number; text: string; size?: number; spacing?: number }> = ({
  x,
  y,
  text,
  size = 32,
  spacing = 0.32,
}) => {
  const look = useLook();
  return (
    <text
      x={x}
      y={y}
      fontFamily={look.fonts.display}
      fontSize={size}
      letterSpacing={`${spacing}em`}
      fill={look.colors.inkSoft}
      textAnchor="middle"
    >
      {text}
    </text>
  );
};

/**
 * AnimatedMap: renders either a `make_map.py` regional basemap plate OR built-in WORLD_FEATURES
 * inside world coordinates with animated routes, markers, and optional vector SVG children.
 */
export const AnimatedMap: React.FC<{
  map?: MapData;
  x: number;
  y: number;
  s?: number;
  rot?: number;
  mapPlateSrc?: string;
  paperSrc?: string;
  highlightIds?: string[];
  routes?: { d: string; t: SecLike; dur: number; color?: string }[];
  markers?: { x: number; y: number; t: SecLike; label?: string }[];
  svg?: React.ReactNode;
  children?: React.ReactNode;
}> = ({
  map,
  x,
  y,
  s = 0.65,
  rot = -0.6,
  mapPlateSrc,
  paperSrc,
  highlightIds = [],
  routes = [],
  markers = [],
  svg,
  children,
}) => {
  const look = useLook();
  const activeSet = new Set(highlightIds.map((h) => h.toLowerCase()));

  const defaultW = 2400;
  const defaultH = 1350;
  const W = map ? map.w : defaultW;
  const H = map ? map.h : defaultH;
  const pad = 64;

  const builtInShapes: Record<string, string> = {};
  if (!map) {
    for (const feat of WORLD_FEATURES) {
      builtInShapes[feat.id] = feat.polygons
        .map(
          (poly) =>
            poly
              .map(([lon, lat], i) => {
                const px = ((lon + 180) / 360) * W;
                const py = ((82 - lat) / 145) * H;
                return `${i === 0 ? "M" : "L"}${px.toFixed(1)},${py.toFixed(1)}`;
              })
              .join(" ") + " Z"
        )
        .join(" ");
    }
  }
  const shapes = map ? map.shapes : builtInShapes;

  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: W,
        height: H,
        transform: `scale(${s})`,
        transformOrigin: "0 0",
      }}
    >
      <div
        style={{
          position: "absolute",
          left: -pad,
          top: -pad,
          width: W + 2 * pad,
          height: H + 2 * pad,
          background: look.name === "tactical_atlas" ? "#0b1526" : look.colors.paperEdge,
          boxShadow: `0 40px 90px ${look.colors.shadowColor}`,
          transform: `rotate(${rot}deg)`,
        }}
      >
        {paperSrc && look.name !== "tactical_atlas" && (
          <Img
            src={resolveAssetSrc(paperSrc)}
            style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "multiply", opacity: 0.72 }}
          />
        )}
      </div>

      {mapPlateSrc && (
        <Img
          src={resolveAssetSrc(mapPlateSrc)}
          style={{ position: "absolute", width: W, height: H, filter: "brightness(0.62) saturate(0.75)" }}
        />
      )}

      <svg width={W} height={H} style={{ position: "absolute", overflow: "hidden" }}>
        {Object.entries(shapes).map(([name, d]) => {
          const hit = activeSet.has(name.toLowerCase());
          return (
            <path
              key={name}
              d={d}
              fillRule="evenodd"
              fill={
                hit
                  ? `rgba(${NATION.aggressor},0.46)`
                  : look.name === "tactical_atlas"
                    ? "rgba(56,189,248,0.16)"
                    : "rgba(214,196,150,0.48)"
              }
              stroke={hit ? look.colors.accent : look.name === "tactical_atlas" ? "rgba(56,189,248,0.55)" : "rgba(45,34,22,0.72)"}
              strokeWidth={hit ? 4.5 : 2.2}
            />
          );
        })}
        {routes.map((rt, idx) => (
          <RouteLine key={idx} d={rt.d} t={rt.t} dur={rt.dur} color={rt.color} />
        ))}
        {markers.map((mk, idx) => (
          <PulseMarker key={idx} x={mk.x} y={mk.y} t={mk.t} label={mk.label} />
        ))}
        {svg}
      </svg>
      {children}
    </div>
  );
};

// ================= CUSTOM VECTOR STAGE & DOCUMENTARY SVG ACTORS =================
const usePop = (t: SecLike, frame?: FrameLike) => {
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  return f < fr(t0) ? 0 : spring({ frame: f - fr(t0), fps, config: { damping: 10, stiffness: 220, mass: 0.6 } });
};

export const CustomSVGStage: React.FC<{
  x: number;
  y: number;
  w?: number;
  h?: number;
  rot?: number;
  t?: SecLike;
  frame?: FrameLike;
  card?: boolean;
  children: React.ReactNode;
}> = ({ x, y, w = 960, h = 620, rot = 0, t = 0, frame, card = true, children }) => {
  const look = useLook();
  const { f: curF, fr, fps } = useSec();
  const f = resolveFrame(frame, curF);
  const t0 = resolveSec(t, 0);
  if (f < fr(t0)) return null;
  const sp = t0 > 0 ? spring({ frame: f - fr(t0), fps, config: look.motion.snappySpring }) : 1;

  return (
    <div
      style={{
        position: "absolute",
        left: x - w / 2,
        top: y - h / 2,
        width: w,
        height: h,
        transform: `rotate(${rot}deg) scale(${interpolate(sp, [0, 1], [0.92, 1]).toFixed(4)})`,
        opacity: Math.min(1, sp * 2),
        background: card ? look.colors.paper : "transparent",
        borderRadius: look.shape.cornerRadius + 6,
        boxShadow: card ? `0 24px 60px ${look.colors.shadowColor}` : undefined,
        border: card ? `2px solid ${look.colors.accent}` : undefined,
        overflow: "hidden",
      }}
    >
      <svg viewBox={`0 0 ${w} ${h}`} style={{ width: "100%", height: "100%" }}>
        {children}
      </svg>
    </div>
  );
};

export const PlaneIcon: React.FC<{ a: [number, number]; b: [number, number]; t: SecLike; t2: SecLike; size?: number }> = ({
  a,
  b,
  t,
  t2,
  size = 110,
}) => {
  const look = useLook();
  const { s, f } = useSec();
  const tStart = resolveSec(t, 0);
  const tEnd = resolveSec(t2, tStart + 1);
  const pop = usePop(tStart);
  if (pop <= 0 || s > tEnd + 0.1) return null;
  const u = interpolate(s, [tStart, tEnd], [0, 1], clamp);
  const x = a[0] + (b[0] - a[0]) * u;
  const y = a[1] + (b[1] - a[1]) * u;
  const ang = (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI;
  const fade = interpolate(s, [tEnd - 0.25, tEnd], [1, 0], clamp);
  const ink = "#2a2118";
  return (
    <g opacity={fade}>
      <g transform={`translate(${x},${y + Math.sin(f / 4) * 3}) rotate(${ang}) scale(${(size / 120) * pop})`}>
        <path d="M-55,0 Q-45,-9 40,-6 Q58,0 40,6 Q-45,9 -55,0 Z" fill={ink} />
        <path d="M-5,-6 L-20,-62 L4,-62 L22,-6 Z M-5,6 L-20,62 L4,62 L22,6 Z" fill="#4a3c2c" stroke={ink} strokeWidth={3} />
        <circle cx={6} cy={-34} r={6} fill={look.colors.accent} />
        <circle cx={6} cy={34} r={6} fill={look.colors.accent} />
      </g>
    </g>
  );
};

export const GearsIcon: React.FC<{ x: number; y: number; r?: number; speed?: number }> = ({
  x,
  y,
  r = 65,
  speed = 1.2,
}) => {
  const look = useLook();
  const { f } = useSec();
  const teeth = Array.from({ length: 8 }, (_, i) => i * 45);
  return (
    <g transform={`translate(${x},${y}) rotate(${f * speed})`}>
      {teeth.map((deg) => (
        <rect key={deg} x={-10} y={-r - 12} width={20} height={24} rx={4} fill={look.colors.ink} transform={`rotate(${deg})`} />
      ))}
      <circle r={r} fill="none" stroke={look.colors.ink} strokeWidth={12} />
      <circle r={r * 0.36} fill={look.colors.accent} />
    </g>
  );
};
