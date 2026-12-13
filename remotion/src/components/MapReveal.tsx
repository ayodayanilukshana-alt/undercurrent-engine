import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { GEO_CITIES, WORLD_FEATURES } from "../data/worldGeo";
import { SafeFrame, TYPE_SCALE, useTheme } from "../theme";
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
  const x = ((lon + 180) / 360) * 1720 + 100;
  const y = ((82 - lat) / 145) * 860 + 110;
  return [x, y];
}

interface Box {
  x: number;
  y: number;
  w: number;
  h: number;
}

function overlaps(a: Box, b: Box, pad = 16): boolean {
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
  const { fps, durationInFrames } = useVideoConfig();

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

  let zoomScale = 1.05;
  let focusX = 960;
  let focusY = 540;
  if (focusCoords.length > 0) {
    const projected = focusCoords.map(project);
    const xs = projected.map((p) => p[0]);
    const ys = projected.map((p) => p[1]);
    focusX = (Math.min(...xs) + Math.max(...xs)) / 2;
    focusY = (Math.min(...ys) + Math.max(...ys)) / 2;
    const span = Math.max(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys));
    zoomScale = span < 280 ? 2.0 : span < 680 ? 1.58 : 1.22;
  }

  const camP = interpolate(frame, [0, Math.max(24, durationInFrames)], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const curScale = interpolate(camP, [0, 1], [1.0, zoomScale]);
  const curTx = interpolate(camP, [0, 1], [0, (960 - focusX) * 0.72]);
  const curTy = interpolate(camP, [0, 1], [0, (540 - focusY) * 0.72]);

  const routeDash = 2000;
  const routeStart = Math.round(durationInFrames * 0.16);
  const routeEnd = Math.max(routeStart + 16, Math.round(durationInFrames * 0.65));
  const routeProgress = interpolate(frame, [routeStart, routeEnd], [routeDash, 0], {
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

  const toScreen = ([mx, my]: [number, number]): [number, number] => [
    960 + curScale * (mx - 960 + curTx),
    540 + curScale * (my - 540 + curTy),
  ];

  const placedBoxes: Box[] = [];
  const placedLabels = rawLabels.map((lbl) => {
    const [sx, sy] = toScreen(lbl.pt);
    const boxW = Math.max(150, lbl.name.length * 19 + 34);
    const boxH = 52;
    const offsets: [number, number][] = [
      [28, -boxH - 22],
      [-boxW - 28, -boxH - 22],
      [28, 24],
      [-boxW - 28, 24],
      [34, -boxH - 92],
      [-boxW - 34, 92],
    ];
    let chosen: Box = { x: sx + 28, y: sy - boxH - 22, w: boxW, h: boxH };
    for (const [ox, oy] of offsets) {
      const cand: Box = {
        x: Math.max(128, Math.min(1920 - 128 - boxW, sx + ox)),
        y: Math.max(190, Math.min(1080 - 96 - boxH, sy + oy)),
        w: boxW,
        h: boxH,
      };
      if (!placedBoxes.some((b) => overlaps(b, cand))) {
        chosen = cand;
        break;
      }
    }
    placedBoxes.push(chosen);
    return { ...lbl, sx, sy, box: chosen, anchorX: chosen.x + chosen.w / 2, anchorY: chosen.y + chosen.h / 2 };
  });

  const landBase = hexWithAlpha(theme.colors.ink, 0.14);
  const landActive = hexWithAlpha(theme.colors.accent2, 0.48);
  const ringPulse = (frame * 4.2) % 96;

  return (
    <AbsoluteFill>
      {/* Full-bleed edge-to-edge cartography */}
      <svg viewBox="0 0 1920 1080" style={{ width: "100%", height: "100%" }}>
        <g transform={`translate(960, 540) scale(${curScale.toFixed(3)}) translate(${(-960 + curTx).toFixed(2)}, ${(-540 + curTy).toFixed(2)})`}>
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
                  stroke={isHit ? theme.colors.accent1 : hexWithAlpha(theme.colors.ink, 0.36)}
                  strokeWidth={(isHit ? theme.stroke * 1.15 : 1.5) / curScale}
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
                strokeWidth={Math.max(6, theme.stroke * 2) / curScale}
                strokeLinecap="round"
                strokeDasharray={routeDash}
                strokeDashoffset={routeProgress}
              />
              <path
                d={routePath}
                fill="none"
                stroke="#FFFFFF"
                strokeWidth={2.5 / curScale}
                strokeDasharray="18 34"
                strokeDashoffset={-frame * 7}
                opacity={0.85}
              />
            </>
          )}
        </g>

        {placedLabels.map((lbl, i) => {
          const delay = Math.round(durationInFrames * 0.28) + i * 7;
          const sp = spring({ frame: Math.max(0, frame - delay), fps, config: { damping: 12, stiffness: 230 } });
          return (
            <g key={i} opacity={interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" })}>
              <line x1={lbl.sx} y1={lbl.sy} x2={lbl.anchorX} y2={lbl.anchorY} stroke={theme.colors.accent1} strokeWidth="3" strokeDasharray="5 5" />
              <circle cx={lbl.sx} cy={lbl.sy} r={14 + ringPulse * 0.42} fill="none" stroke={theme.colors.accent1} strokeWidth="3" opacity={1 - ringPulse / 96} />
              <circle cx={lbl.sx} cy={lbl.sy} r="10" fill={theme.colors.accent1} stroke={theme.colors.bg} strokeWidth="3" />
              <rect
                x={lbl.box.x}
                y={lbl.box.y}
                width={lbl.box.w}
                height={lbl.box.h}
                rx={theme.radius}
                fill={theme.colors.cardSurface}
                stroke={theme.colors.accent1}
                strokeWidth="3"
              />
              <text
                x={lbl.box.x + lbl.box.w / 2}
                y={lbl.box.y + 36}
                textAnchor="middle"
                fill={theme.colors.cardInk}
                fontFamily={theme.fonts.body}
                fontSize={28}
                fontWeight="700"
              >
                {lbl.name}
              </text>
            </g>
          );
        })}
      </svg>

      {title && (
        <SafeFrame style={{ justifyContent: "flex-start", alignItems: "flex-start", pointerEvents: "none" }}>
          <div
            style={{
              fontSize: TYPE_SCALE.sectionTitle.fontSize,
              fontWeight: TYPE_SCALE.sectionTitle.fontWeight,
              lineHeight: TYPE_SCALE.sectionTitle.lineHeight,
              maxWidth: TYPE_SCALE.sectionTitle.maxWidth,
              textWrap: "balance",
              color: theme.colors.ink,
              backgroundColor: hexWithAlpha(theme.colors.bg, 0.84),
              padding: "12px 26px",
              borderLeft: `8px solid ${theme.colors.accent1}`,
              borderRadius: theme.radius,
            }}
          >
            <SmartText text={title} isDisplay />
          </div>
        </SafeFrame>
      )}
    </AbsoluteFill>
  );
};
