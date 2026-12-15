// UNDERCURRENT V9 — Universal SVG Path Sampler & Deterministic Wobble Engine
// Parses ANY SVG `d` string (M, L, H, V, C, Q, Z) into dense polylines so the
// Artist Hand physically traces AI-invented custom drawings stroke-by-stroke!

export type Pt = [number, number];

export interface TimedStroke {
  points: Pt[];
  tStart: number;
  tEnd: number;
  color: string;
  width: number;
  fill?: string;
}

export function seededRand(seed: number): () => number {
  let s = (Math.floor(seed * 9973) + 1234567) >>> 0;
  return () => {
    s = (s * 1664525 + 1013904223) >>> 0;
    return s / 4294967296;
  };
}

export function ptsToPath(pts: Pt[]): string {
  if (!pts || pts.length === 0) return "";
  if (pts.length === 1) return `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  let d = `M ${pts[0][0].toFixed(1)} ${pts[0][1].toFixed(1)}`;
  for (let i = 1; i < pts.length; i++) {
    d += ` L ${pts[i][0].toFixed(1)} ${pts[i][1].toFixed(1)}`;
  }
  return d;
}

/** Parse standard SVG path commands (M/m, L/l, H/h, V/v, Q/q, C/c, Z/z) into world-scaled polyline points */
export function svgPathToPoints(d: string, offsetX: number, offsetY: number, scale: number): Pt[] {
  if (!d || typeof d !== "string") return [];
  const tokens = d.match(/[MmLlHhVvQqCcZz]|[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?/g);
  if (!tokens) return [];

  const rawPts: Pt[] = [];
  let cx = 0;
  let cy = 0;
  let startX = 0;
  let startY = 0;
  let cmd = "M";
  let i = 0;

  const num = () => (i < tokens.length ? parseFloat(tokens[i++]) || 0 : 0);

  while (i < tokens.length) {
    const tk = tokens[i];
    if (/^[A-Za-z]$/.test(tk)) {
      cmd = tk;
      i++;
      if (cmd === "Z" || cmd === "z") {
        if (rawPts.length > 0 && (cx !== startX || cy !== startY)) {
          rawPts.push([startX, startY]);
          cx = startX;
          cy = startY;
        }
        continue;
      }
    }

    if (cmd === "M" || cmd === "m") {
      const nx = cmd === "m" ? cx + num() : num();
      const ny = cmd === "m" ? cy + num() : num();
      cx = startX = nx;
      cy = startY = ny;
      rawPts.push([cx, cy]);
      cmd = cmd === "m" ? "l" : "L";
    } else if (cmd === "L" || cmd === "l") {
      const nx = cmd === "l" ? cx + num() : num();
      const ny = cmd === "l" ? cy + num() : num();
      cx = nx;
      cy = ny;
      rawPts.push([cx, cy]);
    } else if (cmd === "H" || cmd === "h") {
      const nx = cmd === "h" ? cx + num() : num();
      cx = nx;
      rawPts.push([cx, cy]);
    } else if (cmd === "V" || cmd === "v") {
      const ny = cmd === "v" ? cy + num() : num();
      cy = ny;
      rawPts.push([cx, cy]);
    } else if (cmd === "Q" || cmd === "q") {
      const x1 = cmd === "q" ? cx + num() : num();
      const y1 = cmd === "q" ? cy + num() : num();
      const x2 = cmd === "q" ? cx + num() : num();
      const y2 = cmd === "q" ? cy + num() : num();
      for (let st = 1; st <= 10; st++) {
        const u = st / 10;
        rawPts.push([
          (1 - u) ** 2 * cx + 2 * (1 - u) * u * x1 + u ** 2 * x2,
          (1 - u) ** 2 * cy + 2 * (1 - u) * u * y1 + u ** 2 * y2,
        ]);
      }
      cx = x2;
      cy = y2;
    } else if (cmd === "C" || cmd === "c") {
      const x1 = cmd === "c" ? cx + num() : num();
      const y1 = cmd === "c" ? cy + num() : num();
      const x2 = cmd === "c" ? cx + num() : num();
      const y2 = cmd === "c" ? cy + num() : num();
      const x3 = cmd === "c" ? cx + num() : num();
      const y3 = cmd === "c" ? cy + num() : num();
      for (let st = 1; st <= 12; st++) {
        const u = st / 12;
        rawPts.push([
          (1 - u) ** 3 * cx + 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u ** 2 * x2 + u ** 3 * x3,
          (1 - u) ** 3 * cy + 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u ** 2 * y2 + u ** 3 * y3,
        ]);
      }
      cx = x3;
      cy = y3;
    } else {
      i++;
    }
  }

  return rawPts.map(([px, py]) => [offsetX + px * scale, offsetY + py * scale]);
}

export function samplePolyline(pts: Pt[], u: number): { x: number; y: number } {
  if (!pts || pts.length === 0) return { x: 0, y: 0 };
  if (pts.length === 1) return { x: pts[0][0], y: pts[0][1] };
  const clamped = Math.max(0, Math.min(1, u));
  const segLens: number[] = [];
  let total = 0;
  for (let i = 1; i < pts.length; i++) {
    const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]);
    segLens.push(l);
    total += l;
  }
  if (total < 1e-4) return { x: pts[0][0], y: pts[0][1] };
  const target = clamped * total;
  let acc = 0;
  for (let i = 0; i < segLens.length; i++) {
    const l = segLens[i];
    if (acc + l >= target || i === segLens.length - 1) {
      const f = l > 1e-4 ? Math.max(0, Math.min(1, (target - acc) / l)) : 0;
      return {
        x: pts[i][0] + (pts[i + 1][0] - pts[i][0]) * f,
        y: pts[i][1] + (pts[i + 1][1] - pts[i][1]) * f,
      };
    }
    acc += l;
  }
  const last = pts[pts.length - 1];
  return { x: last[0], y: last[1] };
}

export function roughLine(x1: number, y1: number, x2: number, y2: number, seed = 1, wobble = 2.8): Pt[] {
  const rnd = seededRand(seed);
  const dist = Math.hypot(x2 - x1, y2 - y1);
  const steps = Math.max(5, Math.min(22, Math.round(dist / 26)));
  const nx = dist > 1 ? -(y2 - y1) / dist : 0;
  const ny = dist > 1 ? (x2 - x1) / dist : 0;
  const pts: Pt[] = [];
  for (let i = 0; i <= steps; i++) {
    const u = i / steps;
    const fade = Math.sin(u * Math.PI);
    const j = (rnd() - 0.5) * 2 * wobble * fade + Math.sin(u * Math.PI * 2 + seed) * (wobble * 0.4) * fade;
    pts.push([x1 + (x2 - x1) * u + nx * j, y1 + (y2 - y1) * u + ny * j]);
  }
  return pts;
}

export function roughArrow(a: Pt, c: Pt, b: Pt, seed = 1, headSize = 22): Pt[][] {
  const rnd = seededRand(seed);
  const shaft: Pt[] = [];
  for (let i = 0; i <= 16; i++) {
    const u = i / 16;
    const x = (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u ** 2 * b[0];
    const y = (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u ** 2 * b[1];
    const fade = Math.sin(u * Math.PI);
    shaft.push([x + (rnd() - 0.5) * 2.4 * fade, y + (rnd() - 0.5) * 2.4 * fade]);
  }
  const prev = shaft[shaft.length - 3];
  const ang = Math.atan2(b[1] - prev[1], b[0] - prev[0]);
  const head: Pt[] = [
    [b[0] + Math.cos(ang + Math.PI * 0.8) * headSize, b[1] + Math.sin(ang + Math.PI * 0.8) * headSize],
    [b[0], b[1]],
    [b[0] + Math.cos(ang - Math.PI * 0.8) * headSize, b[1] + Math.sin(ang - Math.PI * 0.8) * headSize],
  ];
  return [shaft, head];
}

export function roughEllipse(cx: number, cy: number, rx: number, ry: number, seed = 1, wobble = 0.04): Pt[] {
  const rnd = seededRand(seed);
  const pts: Pt[] = [];
  for (let i = 0; i <= 32; i++) {
    const a = -2.1 + (i / 32) * Math.PI * 2.12;
    const w = 1 + wobble * Math.sin(a * 3 + seed) + (rnd() - 0.5) * wobble;
    const drift = 1 + (i / 32) * 0.03;
    pts.push([cx + Math.cos(a) * rx * w * drift, cy + Math.sin(a) * ry * w]);
  }
  return pts;
}

export function roughRect(x: number, y: number, w: number, h: number, seed = 1, wobble = 3.0): Pt[][] {
  const ov = 4;
  return [
    roughLine(x - ov, y, x + w + ov, y + 1.5, seed + 1, wobble),
    roughLine(x + w, y - ov, x + w - 1.5, y + h + ov, seed + 2, wobble),
    roughLine(x + w + ov, y + h, x - ov, y + h - 1.5, seed + 3, wobble),
    roughLine(x, y + h + ov, x + 1.5, y - ov, seed + 4, wobble),
  ];
}

export function transformStrokes(rawStrokes: Pt[][], cx: number, cy: number, size: number): Pt[][] {
  const half = size / 2;
  const sc = size / 100;
  return rawStrokes.map((st) => st.map(([px, py]) => [cx - half + px * sc, cy - half + py * sc]));
}

/** Strictly monotonic [tStart, tEnd] stroke scheduler (guaranteed tEnd > tStart always!) */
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
  const scale = span / rawDurs.reduce((a, b) => a + b, 0);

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
