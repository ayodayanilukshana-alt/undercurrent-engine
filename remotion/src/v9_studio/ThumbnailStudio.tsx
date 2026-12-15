// UNDERCURRENT V9.4 — Exact Arandano 13 / TikTak Draw Full-Bleed Viral Thumbnails (1280x720)
// Matches the exact visual hierarchy of the reference:
// - Full-bleed razor-sharp 2D adult graphic-novel comic illustration edge-to-edge
// - Natural 2-to-4 word punchy headline in bold Anton/Impact with heavy crisp black outline + hard comic shadow
// - Vibrant comic yellow (#FFDF1E) & stark white (#FFFFFF), positioned cleanly in left negative space!

import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import PLAN_RAW from "./v9_plan.json";
import { V9Plan } from "./types";

const PLAN = PLAN_RAW as unknown as V9Plan;
const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

const titleFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Anton', 'V9Bebas', Impact, 'Arial Black', sans-serif";

function fitStrokeText(txt: string, maxPx: number, maxWidth: number, isSi: boolean): number {
  const len = Math.max(1, txt.trim().length);
  const ratio = isSi ? 0.74 : 0.51;
  return Math.max(58, Math.min(maxPx, Math.floor(maxWidth / (len * ratio))));
}

const V9ThumbFonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Anton'; src: url('${staticFile("v9/fonts/Anton-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/Anton-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Bebas'; src: url('${staticFile("v9/fonts/BebasNeue-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/BebasNeue-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v9/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

const ComicImpactStack: React.FC<{
  lines: { text: string; color: string }[];
  x: number;
  y: number;
  maxWidth: number;
  maxFontSize: number;
  lang: string;
  rotateDeg?: number;
}> = ({ lines, x, y, maxWidth, maxFontSize, lang, rotateDeg = -1.8 }) => {
  const cleanLines = lines.filter((l) => l.text && l.text.trim().length > 0);
  if (cleanLines.length === 0) return null;

  let curY = y;
  return (
    <g transform={`rotate(${rotateDeg}, ${x}, ${y})`}>
      {cleanLines.map((ln, idx) => {
        const txt = ln.text.trim();
        const isSi = hasSinhala(txt);
        const fSize = fitStrokeText(txt, maxFontSize, maxWidth, isSi);
        const strokeW = Math.max(14, Math.round(fSize * 0.18));
        const lineY = curY + fSize * 0.88;
        curY += fSize * 1.00;
        return (
          <g key={idx}>
            <text
              x={x + 6}
              y={lineY + 9}
              textAnchor="start"
              fontFamily={titleFont(txt, lang)}
              fontSize={fSize}
              fontWeight={700}
              fill="rgba(0,0,0,0.92)"
              stroke="rgba(0,0,0,0.92)"
              strokeWidth={strokeW}
              strokeLinejoin="round"
              paintOrder="stroke fill"
            >
              {txt}
            </text>
            <text
              x={x}
              y={lineY}
              textAnchor="start"
              fontFamily={titleFont(txt, lang)}
              fontSize={fSize}
              fontWeight={700}
              fill={ln.color}
              stroke="#050608"
              strokeWidth={strokeW}
              strokeLinejoin="round"
              strokeLinecap="round"
              paintOrder="stroke fill"
              letterSpacing={isSi ? "0.01em" : "0.02em"}
            >
              {txt}
            </text>
          </g>
        );
      })}
    </g>
  );
};

export const ThumbnailStudio: React.FC = () => {
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail;

  const l1 = String(th?.line1 ?? "THE HIDDEN").trim().toUpperCase();
  const l2 = String(th?.line2 ?? "TRUTH").trim().toUpperCase();
  const artUrl = th?.hero_art_src ? staticFile(th.hero_art_src) : null;

  // 1. TOP YELLOW BANNER (Like "EXPLORACIONES")
  if (th.style === "tiktak_top_banner_action") {
    const joined = `${l1} ${l2}`.trim();
    const oneLine = joined.length <= 15;
    return (
      <AbsoluteFill style={{ background: "#080b12", overflow: "hidden" }}>
        <V9ThumbFonts />
        {artUrl ? <Img src={artUrl} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
        <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.62) 0%, rgba(0,0,0,0.12) 38%, rgba(0,0,0,0.0) 70%)" }} />
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <ComicImpactStack
            lines={oneLine ? [{ text: joined, color: "#FFDF1E" }] : [{ text: l1, color: "#FFDF1E" }, { text: l2, color: "#FFFFFF" }]}
            x={46}
            y={36}
            maxWidth={920}
            maxFontSize={oneLine ? 132 : 114}
            lang={lang}
            rotateDeg={-1.0}
          />
        </svg>
      </AbsoluteFill>
    );
  }

  // 2. WHITE TOP + YELLOW BOTTOM (Like "SE ME SUBIO EL MUERTO" / "SE MOVIO MI REFLEJO")
  if (th.style === "tiktak_top_left_drama") {
    return (
      <AbsoluteFill style={{ background: "#080b12", overflow: "hidden" }}>
        <V9ThumbFonts />
        {artUrl ? <Img src={artUrl} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
        <AbsoluteFill style={{ background: "linear-gradient(95deg, rgba(0,0,0,0.68) 0%, rgba(0,0,0,0.28) 38%, rgba(0,0,0,0.0) 62%)" }} />
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <ComicImpactStack
            lines={[
              { text: l1, color: "#FFFFFF" },
              { text: l2, color: "#FFDF1E" },
            ]}
            x={50}
            y={74}
            maxWidth={540}
            maxFontSize={138}
            lang={lang}
            rotateDeg={-1.8}
          />
        </svg>
      </AbsoluteFill>
    );
  }

  // 3. BOLD YELLOW LEFT STACK (Like "DEEP WEB" / "REDES SOCIALES")
  return (
    <AbsoluteFill style={{ background: "#080b12", overflow: "hidden" }}>
      <V9ThumbFonts />
      {artUrl ? <Img src={artUrl} style={{ width: "100%", height: "100%", objectFit: "cover" }} /> : null}
      <AbsoluteFill style={{ background: "linear-gradient(95deg, rgba(0,0,0,0.64) 0%, rgba(0,0,0,0.24) 38%, rgba(0,0,0,0.0) 62%)" }} />
      <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <ComicImpactStack
          lines={[
            { text: l1, color: "#FFDF1E" },
            { text: l2, color: "#FFDF1E" },
          ]}
          x={52}
          y={170}
          maxWidth={535}
          maxFontSize={148}
          lang={lang}
          rotateDeg={-2.0}
        />
      </svg>
    </AbsoluteFill>
  );
};
