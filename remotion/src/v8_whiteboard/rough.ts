// UNDERCURRENT V8 — Deterministic Hand-Drawn Wobble Engine & Exact Stroke Tip Sampler
// Computes authentic organic Sharpie/marker paths AND exact (x, y) tip coordinates
// so the illustrated Artist Hand physically traces EVERY SINGLE STROKE on screen!

export type Pt = [number, number];

export interface TimedStroke {
  points: Pt[];
  tStart: number;
  tEnd: number;
  color: string;
  width: number;
  fill?: string;
}

/** Deterministic fast PRNG */
export function seededRand(seed: number): () => number {
  let s = (Math.floor(seed * 9973) + 1234567) >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

/** Convert polyline points to smooth SVG path string */
export function ptsToPath(pts: Pt[]): string {
  if (!pts || pts.length === 0) return "";
  if (pts.length === 1) return `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  for (let i = 1; i < pts.length; i++) {
    d += ` L ${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)}`;
  }
  return d;
}

/** Measure total length & sample exact (x, y) along a polyline for progress u in [0..1] */
export function samplePolyline(pts: Pt[], u: number): { x: number; y: number; angle: number } {
  if (!pts || pts.length === 0) return { x: 0, y: 0, angle: 0 };
  if (pts.length === 1) return { x: pts[0][0], y: pts[0][1], angle: 0 };
  const clamped = Math.max(0, Math.min(1, u));
  const segLens: number[] = [];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    segLens.push(l);
    total += l;
  }
  if (total < 1e-4) return { x: pts[0][0], y: pts[0][1], angle: 0 };
  const target = clamped * total;
  let acc = 0;
  for (let i = 0; i < segLens.length; i++) {
    const l = segLens[i];
    if (acc + l >= target || i === segLens.length - 1) {
      const f = l > 1e-4 ? Math.max(0, Math.min(1, (target - acc) / l)) : 0;
      const a = pts[i];
      const b = pts[i + 1];
      return {
        x: a[0] + (b[0] - a[0]) * f,
        y: a[1] + (b[1] - a[1]) * f,
        angle: (Math.atan2(b[1] - a[1], b[0] - a[0]) * 180) / Math.PI,
      };
    }
    acc += l;
  }
  const last = pts[pts.length - 1];
  return { x: last[0], y: last[1], angle: 0 };
}

/** Generate a hand-drawn wobbly line between two points */
export function roughLine(x1: number, y1: number, x2: number, y2: number, seed = 1, wobble = 3.2): Pt[] {
  const rnd = seededRand(seed);
  const dist = Math.hypot(x2 - x1, y2 - y1);
  const steps = Math.max(5, Math.min(24, Math.round(dist / 24)));
  const dx = x2 - x1;
  const dy = y2 - y1;
  const nx = dist > 1 ? -dy / dist : 0;
  const ny = dist > 1 ? dx / dist : 0;
  const pts: Pt[] = [];
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const edgeFade = Math.sin(u * Math.PI);
    const jitter = (rnd() - 0.5) * 2 * wobble * edgeFade + Math.sin(u * Math.PI * 2 + seed) * (wobble * 0.45) * edgeFade;
    pts.push([x1 + dx * u + nx * jitter, y1 + dy * u + ny * jitter]);
  }
  return pts;
}

/** Generate a hand-drawn curved quadratic stroke */
export function roughQuad(a: Pt, c: Pt, b: Pt, seed = 1, wobble = 2.6): Pt[] {
  const rnd = seededRand(seed);
  const steps = 18;
  const pts: Pt[] = [];
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const x = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u ** 2 * b[0];
    const y = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u ** 2 * b[1];
    const fade = Math.sin(u * Math.PI);
    pts.push([x + (rnd() - 0.5) * wobble * fade, y + (rnd() - 0.5) * wobble * fade]);
  }
  return pts;
}

/** Generate a hand-drawn curved arrow (shaft + arrowhead) as 2 strokes */
export function roughArrow(a: Pt, c: Pt, b: Pt, seed = 1, headSize = 22): Pt[][] {
  const shaft = roughQuad(a, c, b, seed, 2.5);
  const prev = shaft[Math.max(0, shaft.length - 3)];
  const ang = Math.atan2(b[1] - prev[1], b[0] - prev[0]);
  const a1 = ang + Math.PI * 0.80;
  const a2 = ang - Math.PI * 0.80;
  const head: Pt[] = [
    [b[0] + Math.cos(a1) * headSize, b[1] + Math.sin(a1) * headSize],
    [b[0], b[1]],
    [b[0] + Math.cos(a2) * headSize, b[1] + Math.sin(a2) * headSize],
  ];
  return [shaft, head];
}

/** Generate a hand-drawn wobbly ellipse/circle with slight natural overlap */
export function roughEllipse(cx: number, cy: number, rx: number, ry: number, seed = 1, wobble = 0.045): Pt[] {
  const rnd = seededRand(seed);
  const N = 34;
  const pts: Pt[] = [];
  for (let i = 0; i <= N; i++) {
    const a = -2.1 + (i / N) * Math.PI * 2.12;
    const w = 1 + wobble * Math.sin(a * 3 + seed) + (rnd() - 0.5) * wobble;
    const drift = 1 + (i / N) * 0.035;
    pts.push([cx + Math.cos(a) * rx * w * drift, cy + Math.sin(a) * ry * w]);
  }
  return pts;
}

/** Generate a hand-drawn wobbly rectangle as 4 overlapping strokes (authentic sketchy corners!) */
export function roughRect(x: number, y: number, w: number, h: number, seed = 1, wobble = 3.2): Pt[][] {
  const ov = 5;
  return [
    roughLine(x - ov, y, x + w + ov, y + 1.5, seed + 1, wobble),
    roughLine(x + w, y - ov, x + w - 1.5, y + h + ov, seed + 2, wobble),
    roughLine(x + w + ov, y + h, x - ov, y + h - 1.5, seed + 3, wobble),
    roughLine(x, y + h + ov, x + 1.5, y - ov, seed + 4, wobble),
  ];
}

/** Transform a local 0..100 icon stroke into world coordinates at (cx, cy) with size S */
export function transformStrokes(rawStrokes: Pt[][], cx: number, cy: number, size: number): Pt[][] {
  const half = size / 2;
  const sc = size / 100;
  return rawStrokes.map((st) => st.map(([px, py]) => [cx - half + px * sc, cy - half + py * sc]));
}

/** Pack a list of raw strokes sequentially inside [t0, t1] proportional to stroke length! */
export function scheduleStrokes(
  raw: { points: Pt[]; color: string; width: number; fill?: string }[],
  t0: number,
  t1: number
): TimedStroke[] {
  if (raw.length === 0) return [];
  const lens = raw.map((r) => {
    let l = 18;
    for (let i = 1; i < r.points.length; i++) {
      l += Math.hypot(r.points[i][0] - r.points[i - 1][0], r.points[i][1] - r.points[i - 1][1]);
    }
    return l;
  });
  const totalLen = Math.max(1, lens.reduce((a, b) => a + b, 0));
  const span = Math.max(0.25, t1 - t0);
  const rawDurs = lens.map((l) => Math.max(0.015, (l / totalLen) * span));
  const rawSum = rawDurs.reduce((a, b) => a + b, 0);
  const scale = span / rawSum;

  const out: TimedStroke[] = [];
  let cursor = t0;
  for (let i = 0; i < raw.length; i++) {
    const dur = Math.max(0.008, rawDurs[i] * scale);
    const tStart = cursor;
    const tEnd = i === raw.length - 1 ? Math.max(tStart + 0.008, t0 + span) : tStart + dur;
    out.push({
      points: raw[i].points,
      tStart,
      tEnd,
      color: raw[i].color,
      width: raw[i].width,
      fill: raw[i].fill,
    });
    cursor = tEnd;
  }
  return out;
}
