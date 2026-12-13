import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { GEO_CITIES, WORLD_FEATURES } from "../data/worldGeo";
import { CardFrame, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface MapLabel {
  name: string;
  cityId?: string;
  coords?: [number, number];
}

export interface MapRevealProps {
  title?: string;
  regionIds?: string[];
  route?: string[];
  labels?: (string | MapLabel)[];
}

function project([lon, lat]: [number, number]): [number, number] {
  const x = ((lon + 180) / 360) * 1600;
  const y = ((82 - lat) / 145) * 760;
  return [x, y];
}

interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

function overlaps(a: Box, b: Box, pad = 12): boolean {
  return !(
    a.x + a.w + pad <= b.x ||
    b.x + b.w + pad <= a.x ||
    a.y + a.h + pad <= b.y ||
    b.y + b.h + pad <= a.y
  );
}

export const MapReveal: React.FC<MapRevealProps> = ({
  title = "",
  regionIds = [],
  route = [],
  labels = [],
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const activeSet = new Set(regionIds.map((r) => r.toLowerCase()));
  const routePoints = route
    .map((id) => GEO_CITIES[id.toLowerCase()])
    .filter(Boolean)
    .map((c) => ({ ...c, pt: project(c.coords) }));

  const focusCoords: [number, number][] = [];
  for (const f of WORLD_FEATURES) {
    if (activeSet.has(f.id)) focusCoords.push(f.center);
  }
  for (const rp of routePoints) focusCoords.push(rp.coords);

  let zoomScale = 1.0;
  let focusX = 800;
  let focusY = 380;
  if (focusCoords.length > 0) {
    const projected = focusCoords.map(project);
    const xs = projected.map((p) => p[0]);
    const ys = projected.map((p) => p[1]);
    focusX = (Math.min(...xs) + Math.max(...xs)) / 2;
    focusY = (Math.min(...ys) + Math.max(...ys)) / 2;
    const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
    zoomScale = span < 260 ? 2.0 : span < 600 ? 1.5 : 1.15;
  }

  const camP = interpolate(frame, [0, Math.max(18, theme.durationFrames + 12)], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const curScale = interpolate(camP, [0, 1], [1.0, zoomScale]);
  const curTx = interpolate(camP, [0, 1], [0, (800 - focusX) * 0.65]);
  const curTy = interpolate(camP, [0, 1], [0, (380 - focusY) * 0.65]);

  const routeDash = 1800;
  const routeProgress = interpolate(frame, [6, 36], [routeDash, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const routePath = routePoints.map((rp, idx) => `${idx === 0 ? "M" : "L"} ${rp.pt[0].toFixed(1)} ${rp.pt[1].toFixed(1)}`).join(" ");
  const rawLabels: { name: string; pt: [number, number] }[] = [];
  for (const l of labels) {
    if (typeof l === "string") {
      const c = GEO_CITIES[l.toLowerCase()];
      if (c) rawLabels.push({ name: c.name, pt: project(c.coords) });
    } else if (l.coords) {
      rawLabels.push({ name: l.name, pt: project(l.coords) });
    } else if (l.cityId && GEO_CITIES[l.cityId.toLowerCase()]) {
      rawLabels.push({ name: l.name, pt: project(GEO_CITIES[l.cityId.toLowerCase()].coords) });
    }
  }
  if (rawLabels.length === 0) {
    for (const rp of routePoints) rawLabels.push({ name: rp.name, pt: rp.pt });
  }

  // Transform map coordinates into SVG viewport space (0..1600, 0..760) for collision-free label placement!
  const toScreen = ([mx, my]: [number, number]): [number, number] => [
    800 + curScale * (mx - 800 + curTx),
    380 + curScale * (my - 380 + curTy),
  ];

  const placedBoxes: Box[] = [];
  const labelFontSize = 40;
  const placedLabels = rawLabels.map((lbl) => {
    const [sx, sy] = toScreen(lbl.pt);
    const boxW = Math.max(170, lbl.name.length * 24 + 36);
    const boxH = 60;
    const offsets: [number, number][] = [
      [26, -boxH - 18],
      [-boxW - 26, -boxH - 18],
      [26, 20],
      [-boxW - 26, 20],
      [34, -boxH - 86],
      [-boxW - 34, 86],
      [34, 92],
    ];
    let chosen: Box = { x: sx + 26, y: sy - boxH - 18, w: boxW, h: boxH };
    for (const [ox, oy] of offsets) {
      const cand: Box = {
        x: Math.max(16, Math.min(1584 - boxW, sx + ox)),
        y: Math.max(16, Math.min(744 - boxH, sy + oy)),
        w: boxW,
        h: boxH,
      };
      if (!placedBoxes.some((b) => overlaps(b, cand))) {
        chosen = cand;
        break;
      }
    }
    placedBoxes.push(chosen);
    const anchorX = chosen.x + chosen.w / 2;
    const anchorY = chosen.y + chosen.h / 2;
    return { ...lbl, sx, sy, box: chosen, anchorX, anchorY };
  });

  const isDarkSurface = theme.colors.isDark || theme.world === "gallery_spotlight" || theme.world === "dark_tactical_ui";
  const landBase = isDarkSurface ? hexWithAlpha(theme.colors.cardInk, 0.16) : hexWithAlpha(theme.colors.cardInk, 0.14);
  const landActive = hexWithAlpha(theme.colors.accent2, 0.48);
  const gridStroke = hexWithAlpha(theme.colors.cardInk, 0.11);
  const ringPulse = (frame * 3.5) % 90;

  return (
    <AbsoluteFill style={{ padding: theme.margin }}>
      {title && (
        <div style={{ fontSize: 54, fontWeight: 800, color: theme.colors.ink, marginBottom: 24, zIndex: 2 }}>
          <SmartText text={title} isDisplay />
        </div>
      )}

      <CardFrame style={{ flex: 1, overflow: "hidden", position: "relative", padding: 18 }}>
        <svg viewBox="0 0 1600 760" style={{ width: "100%", height: "100%" }}>
          {[150, 300, 450, 600].map((y) => (
            <line key={y} x1="0" y1={y} x2="1600" y2={y} stroke={gridStroke} strokeWidth="1.2" strokeDasharray="6 8" />
          ))}
          {[320, 640, 960, 1280].map((x) => (
            <line key={x} x1={x} y1="0" x2={x} y2="760" stroke={gridStroke} strokeWidth="1.2" strokeDasharray="6 8" />
          ))}

          {/* Transformed world geography + animated route */}
          <g transform={`translate(800, 380) scale(${curScale.toFixed(3)}) translate(${(-800 + curTx).toFixed(2)}, ${(-380 + curTy).toFixed(2)})`}>
            {WORLD_FEATURES.map((feat) => {
              const isHit = activeSet.has(feat.id);
              return feat.polygons.map((poly, pi) => {
                const d =
                  poly
                    .map((pt, idx) => {
                      const [px, py] = project(pt);
                      return `${idx === 0 ? "M" : "L"} ${px.toFixed(1)} ${py.toFixed(1)}`;
                    })
                    .join(" ") + " Z";
                return (
                  <path
                    key={`${feat.id}-${pi}`}
                    d={d}
                    fill={isHit ? landActive : landBase}
                    stroke={isHit ? theme.colors.accent1 : hexWithAlpha(theme.colors.cardInk, 0.38)}
                    strokeWidth={(isHit ? theme.stroke * 1.15 : 1.6) / curScale}
                  />
                );
              });
            })}

            {routePoints.length >= 2 && (
              <>
                <path
                  d={routePath}
                  fill="none"
                  stroke={theme.colors.accent1}
                  strokeWidth={Math.max(5, theme.stroke * 1.8) / curScale}
                  strokeLinecap="round"
                  strokeDasharray={routeDash}
                  strokeDashoffset={routeProgress}
                />
                <path
                  d={routePath}
                  fill="none"
                  stroke={theme.colors.cardInk}
                  strokeWidth={2.5 / curScale}
                  strokeDasharray="16 32"
                  strokeDashoffset={-frame * 5}
                  opacity={0.75}
                />
              </>
            )}
          </g>

          {/* Collision-free screen-space pins, radar rings, leader lines & >=40px labels */}
          {placedLabels.map((lbl, i) => {
            const sp = spring({ frame: Math.max(0, frame - 6 - i * 4), fps, config: { damping: 12, stiffness: 220 } });
            return (
              <g key={i} opacity={interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" })}>
                <line
                  x1={lbl.sx}
                  y1={lbl.sy}
                  x2={lbl.anchorX}
                  y2={lbl.anchorY}
                  stroke={theme.colors.accent1}
                  strokeWidth="2.5"
                  strokeDasharray="4 4"
                />
                <circle cx={lbl.sx} cy={lbl.sy} r={14 + ringPulse * 0.35} fill="none" stroke={theme.colors.accent1} strokeWidth="2.5" opacity={1 - ringPulse / 90} />
                <circle cx={lbl.sx} cy={lbl.sy} r="10" fill={theme.colors.accent1} stroke={theme.colors.cardSurface} strokeWidth="3" />
                <rect
                  x={lbl.box.x}
                  y={lbl.box.y}
                  width={lbl.box.w}
                  height={lbl.box.h}
                  rx={theme.radius}
                  fill={theme.colors.cardSurface}
                  stroke={theme.colors.accent1}
                  strokeWidth="2.5"
                />
                <text
                  x={lbl.box.x + lbl.box.w / 2}
                  y={lbl.box.y + 42}
                  textAnchor="middle"
                  fill={theme.colors.cardInk}
                  fontFamily={theme.fonts.body}
                  fontSize={labelFontSize}
                  fontWeight="700"
                >
                  {lbl.name}
                </text>
              </g>
            );
          })}
        </svg>
      </CardFrame>
    </AbsoluteFill>
  );
};
