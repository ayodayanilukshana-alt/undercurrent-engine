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

  // Compute deterministic bounding focus for active regions/route
  const focusCoords: [number, number][] = [];
  for (const f of WORLD_FEATURES) {
    if (activeSet.has(f.id)) focusCoords.push(f.center);
  }
  for (const rp of routePoints) {
    focusCoords.push(rp.coords);
  }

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
    zoomScale = span < 260 ? 2.1 : span < 600 ? 1.55 : 1.15;
  }

  const camP = interpolate(frame, [0, Math.max(18, theme.durationFrames + 12)], [0, 1], {
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const curScale = interpolate(camP, [0, 1], [1.0, zoomScale]);
  const curTx = interpolate(camP, [0, 1], [0, (800 - focusX) * 0.68]);
  const curTy = interpolate(camP, [0, 1], [0, (380 - focusY) * 0.68]);

  const routeDash = 1800;
  const routeProgress = interpolate(frame, [6, 36], [routeDash, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });

  const routePath = routePoints.map((rp, idx) => `${idx === 0 ? "M" : "L"} ${rp.pt[0].toFixed(1)} ${rp.pt[1].toFixed(1)}`).join(" ");
  const resolvedLabels: { name: string; pt: [number, number] }[] = [];
  for (const l of labels) {
    if (typeof l === "string") {
      const c = GEO_CITIES[l.toLowerCase()];
      if (c) resolvedLabels.push({ name: c.name, pt: project(c.coords) });
    } else if (l.coords) {
      resolvedLabels.push({ name: l.name, pt: project(l.coords) });
    } else if (l.cityId && GEO_CITIES[l.cityId.toLowerCase()]) {
      resolvedLabels.push({ name: l.name, pt: project(GEO_CITIES[l.cityId.toLowerCase()].coords) });
    }
  }
  if (resolvedLabels.length === 0) {
    for (const rp of routePoints) resolvedLabels.push({ name: rp.name, pt: rp.pt });
  }

  const landBase = theme.colors.isDark ? hexWithAlpha(theme.colors.ink, 0.16) : hexWithAlpha(theme.colors.ink, 0.12);
  const landActive = hexWithAlpha(theme.colors.accent2, 0.45);
  const gridStroke = hexWithAlpha(theme.colors.ink, 0.09);

  return (
    <AbsoluteFill style={{ padding: theme.margin }}>
      {title && (
        <div style={{ fontSize: 52, fontWeight: 800, color: theme.colors.ink, marginBottom: 24, zIndex: 2 }}>
          <SmartText text={title} isDisplay />
        </div>
      )}

      <CardFrame style={{ flex: 1, overflow: "hidden", position: "relative", padding: 20 }}>
        <svg viewBox="0 0 1600 760" style={{ width: "100%", height: "100%" }}>
          {/* Latitude / Longitude graticules */}
          {[150, 300, 450, 600].map((y) => (
            <line key={y} x1="0" y1={y} x2="1600" y2={y} stroke={gridStroke} strokeWidth="1.2" strokeDasharray="6 8" />
          ))}
          {[320, 640, 960, 1280].map((x) => (
            <line key={x} x1={x} y1="0" x2={x} y2="760" stroke={gridStroke} strokeWidth="1.2" strokeDasharray="6 8" />
          ))}

          <g transform={`translate(800, 380) scale(${curScale.toFixed(3)}) translate(${(-800 + curTx).toFixed(2)}, ${(-380 + curTy).toFixed(2)})`}>
            {WORLD_FEATURES.map((feat) => {
              const isHit = activeSet.has(feat.id);
              return feat.polygons.map((poly, pi) => {
                const d = poly.map((pt, idx) => {
                  const [px, py] = project(pt);
                  return `${idx === 0 ? "M" : "L"} ${px.toFixed(1)} ${py.toFixed(1)}`;
                }).join(" ") + " Z";
                return (
                  <path
                    key={`${feat.id}-${pi}`}
                    d={d}
                    fill={isHit ? landActive : landBase}
                    stroke={isHit ? theme.colors.accent1 : hexWithAlpha(theme.colors.ink, 0.35)}
                    strokeWidth={(isHit ? theme.stroke * 1.1 : 1.6) / curScale}
                  />
                );
              });
            })}

            {routePoints.length >= 2 && (
              <path
                d={routePath}
                fill="none"
                stroke={theme.colors.accent1}
                strokeWidth={Math.max(4, theme.stroke * 1.6) / curScale}
                strokeLinecap="round"
                strokeDasharray={routeDash}
                strokeDashoffset={routeProgress}
              />
            )}

            {resolvedLabels.map((lbl, i) => {
              const sp = spring({ frame: Math.max(0, frame - 8 - i * 4), fps, config: { damping: 12, stiffness: 220 } });
              const fontSize = Math.max(40, Math.round(42 / curScale));
              const boxW = Math.max(180, lbl.name.length * (fontSize * 0.62) + 32);
              const boxH = fontSize + 24;
              return (
                <g key={i} transform={`translate(${lbl.pt[0].toFixed(1)}, ${lbl.pt[1].toFixed(1)}) scale(${sp})`}>
                  <circle r={14 / curScale} fill={theme.colors.accent1} opacity="0.28" />
                  <circle r={8 / curScale} fill={theme.colors.accent1} stroke={theme.colors.bg} strokeWidth={2.5 / curScale} />
                  <rect
                    x={14 / curScale}
                    y={-boxH / 2}
                    width={boxW}
                    height={boxH}
                    rx={theme.radius / curScale}
                    fill={theme.colors.bg}
                    stroke={theme.colors.accent1}
                    strokeWidth={2 / curScale}
                  />
                  <text
                    x={14 / curScale + 16}
                    y={fontSize * 0.34}
                    fill={theme.colors.ink}
                    fontFamily={theme.fonts.body}
                    fontSize={fontSize}
                    fontWeight="700"
                  >
                    {lbl.name}
                  </text>
                </g>
              );
            })}
          </g>
        </svg>
      </CardFrame>
    </AbsoluteFill>
  );
};
