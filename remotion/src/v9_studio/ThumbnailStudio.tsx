// UNDERCURRENT V9.3 — Full-Bleed TikTak Draw / Arandano 13 Style Viral Thumbnails (1280x720)
// ZERO empty white middle! ZERO boxy frames!
// Entire 1280x720 frame is ONE rich, dramatic, hand-drawn 2D illustrated scene with
// huge thick-black-outlined yellow/white impact text placed directly over the left negative space.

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
  const ratio = isSi ? 0.74 : 0.52;
  return Math.max(54, Math.min(maxPx, Math.floor(maxWidth / (len * ratio))));
}

const V9ThumbFonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Anton'; src: url('${staticFile("v9/fonts/Anton-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/Anton-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Bebas'; src: url('${staticFile("v9/fonts/BebasNeue-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/BebasNeue-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v9/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

/** Heavy TikTak Draw / Comic Outlined Impact Text using SVG stroke+fill (razor-sharp thick black outline!) */
const OutlinedHeadline: React.FC<{
  lines: { text: string; color: string }[];
  x: number;
  y: number;
  maxWidth: number;
  maxFontSize: number;
  lang: string;
  align?: "start" | "middle";
  rotateDeg?: number;
}> = ({ lines, x, y, maxWidth, maxFontSize, lang, align = "start", rotateDeg = -2 }) => {
  const cleanLines = lines.filter((l) => l.text && l.text.trim().length > 0);
  if (cleanLines.length === 0) return null;

  let curY = y;
  return (
    <g transform={`rotate(${rotateDeg}, ${x}, ${y})`}>
      {cleanLines.map((ln, idx) => {
        const txt = ln.text.trim();
        const isSi = hasSinhala(txt);
        const fSize = fitStrokeText(txt, maxFontSize, maxWidth, isSi);
        const strokeW = Math.max(12, Math.round(fSize * 0.17));
        const lineY = curY + fSize * 0.88;
        curY += fSize * 1.04;
        return (
          <g key={idx}>
            {/* Hard comic drop shadow */}
            <text
              x={x + 6}
              y={lineY + 8}
              textAnchor={align}
              fontFamily={titleFont(txt, lang)}
              fontSize={fSize}
              fontWeight={700}
              fill="rgba(0,0,0,0.82)"
              stroke="rgba(0,0,0,0.82)"
              strokeWidth={strokeW}
              strokeLinejoin="round"
              paintOrder="stroke fill"
            >
              {txt}
            </text>
            {/* Thick crisp black outline + vibrant yellow/white fill */}
            <text
              x={x}
              y={lineY}
              textAnchor={align}
              fontFamily={titleFont(txt, lang)}
              fontSize={fSize}
              fontWeight={700}
              fill={ln.color}
              stroke="#080a0f"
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

/** Full-Bleed 1280x720 Cartoon/Illustrated Background Scene (AI 16:9 Art > Full-Bleed AI SVG > Dramatic Fallback) */
const FullBleedIllustratedScene: React.FC<{ accent: string; accent2: string }> = ({ accent, accent2 }) => {
  const th = PLAN.thumbnail;
  const artUrl = th.hero_art_src ? staticFile(th.hero_art_src) : null;

  if (artUrl) {
    return (
      <AbsoluteFill>
        <Img
          src={artUrl}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: "contrast(1.10) saturate(1.16)",
          }}
        />
      </AbsoluteFill>
    );
  }

  // Full-bleed 1280x720 custom AI cartoon SVG scene (zero empty white boxes!)
  if (th.hero_svg_elements && th.hero_svg_elements.trim().length > 20) {
    return (
      <AbsoluteFill style={{ background: "radial-gradient(circle at 72% 48%, #2a344a 0%, #0d121d 80%)" }}>
        <svg
          width={1280}
          height={720}
          viewBox="0 0 1280 720"
          style={{ width: 1280, height: 720, display: "block" }}
          dangerouslySetInnerHTML={{ __html: th.hero_svg_elements }}
        />
      </AbsoluteFill>
    );
  }

  // Dramatic full-bleed cartoon fallback (NEVER an empty white page!)
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 72% 45%, #263248 0%, #0e131e 76%)" }}>
      <svg width={1280} height={720} viewBox="0 0 1280 720">
        {/* Dramatic warm spotlight beam on right */}
        <polygon points="880,-20 1260,720 480,720" fill="rgba(250,204,21,0.14)" />
        {/* Expressive 2D cartoon character silhouette on right */}
        <ellipse cx={910} cy={690} rx={260} ry={170} fill={accent2} stroke="#0a0c10" strokeWidth={12} />
        <circle cx={910} cy={350} r={168} fill="#f4c59f" stroke="#0a0c10" strokeWidth={12} />
        <path d="M 745 310 C 750 140 1070 140 1075 310 C 1020 235 960 220 910 235 C 855 220 795 235 745 310 Z" fill="#181c26" stroke="#0a0c10" strokeWidth={10} />
        {/* Wide shocked eyes */}
        <circle cx={845} cy={345} r={36} fill="#ffffff" stroke="#0a0c10" strokeWidth={8} />
        <circle cx={975} cy={345} r={36} fill="#ffffff" stroke="#0a0c10" strokeWidth={8} />
        <circle cx={840} cy={345} r={12} fill="#0a0c10" />
        <circle cx={970} cy={345} r={12} fill="#0a0c10" />
        {/* Shocked open mouth */}
        <ellipse cx={910} cy={448} rx={36} ry={46} fill="#7f1d1d" stroke="#0a0c10" strokeWidth={8} />
        {/* Floating glowing lightbulb/mystery spark */}
        <circle cx={650} cy={220} r={54} fill="#fde047" stroke="#0a0c10" strokeWidth={9} />
        <path d="M 650 140 L 650 112 M 580 175 L 558 158 M 720 175 L 742 158" stroke={accent} strokeWidth={10} strokeLinecap="round" />
      </svg>
    </AbsoluteFill>
  );
};

export const ThumbnailStudio: React.FC = () => {
  const pal = PLAN.palette;
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail;

  const l1 = String(th?.line1 ?? "THE HIDDEN").trim().toUpperCase();
  const l2 = String(th?.line2 ?? "TRUTH").trim().toUpperCase();
  const num = String(th?.shock_number ?? "").trim().toUpperCase();
  const showThirdLine = num.length > 0 && num.length <= 12 && !l1.includes(num) && !l2.includes(num);

  // ==========================================================================
  // VARIATION 1: TIKTAK TOP BANNER ACTION (Like "EXPLORACIONES" — bold yellow across top-left!)
  // ==========================================================================
  if (th.style === "tiktak_top_banner_action") {
    const singleBanner = `${l1} ${l2}`.trim();
    const useOneLine = singleBanner.length <= 16;
    return (
      <AbsoluteFill style={{ background: "#0b0f18", overflow: "hidden" }}>
        <V9ThumbFonts />
        <FullBleedIllustratedScene accent={pal.accent} accent2={pal.accent2} />

        {/* Subtle Top-Left Atmospheric Scrim so giant yellow letters explode off the screen */}
        <AbsoluteFill
          style={{
            background: "linear-gradient(180deg, rgba(6,8,14,0.72) 0%, rgba(6,8,14,0.22) 38%, rgba(6,8,14,0.08) 72%, rgba(6,8,14,0.36) 100%)",
          }}
        />

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <OutlinedHeadline
            lines={
              useOneLine
                ? [{ text: singleBanner, color: "#facc15" }]
                : [
                    { text: l1, color: "#facc15" },
                    { text: l2, color: "#ffffff" },
                  ]
            }
            x={48}
            y={42}
            maxWidth={960}
            maxFontSize={useOneLine ? 128 : 110}
            lang={lang}
            rotateDeg={-1.2}
          />
          {showThirdLine ? (
            <OutlinedHeadline
              lines={[{ text: num, color: "#ff4444" }]}
              x={52}
              y={545}
              maxWidth={460}
              maxFontSize={114}
              lang={lang}
              rotateDeg={-2.5}
            />
          ) : null}
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // VARIATION 2: TIKTAK TOP-LEFT DRAMA (Like "SE MOVIO MI REFLEJO" / "SE ME SUBIO EL MUERTO")
  // ==========================================================================
  if (th.style === "tiktak_top_left_drama") {
    const lines = [
      { text: l1, color: "#ffffff" },
      { text: l2, color: "#facc15" },
      ...(showThirdLine ? [{ text: num, color: "#fde047" }] : []),
    ];
    return (
      <AbsoluteFill style={{ background: "#0b0f18", overflow: "hidden" }}>
        <V9ThumbFonts />
        <FullBleedIllustratedScene accent={pal.accent} accent2={pal.accent2} />

        {/* Smooth Left-Side Cinematic Shadow Vignette (zero hard edges!) */}
        <AbsoluteFill
          style={{
            background: "linear-gradient(96deg, rgba(6,8,14,0.78) 0%, rgba(6,8,14,0.44) 38%, rgba(6,8,14,0.0) 64%)",
          }}
        />

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <OutlinedHeadline
            lines={lines}
            x={54}
            y={68}
            maxWidth={560}
            maxFontSize={lines.length === 3 ? 116 : 134}
            lang={lang}
            rotateDeg={-2}
          />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // VARIATION 3 (DEFAULT): TIKTAK LEFT BOLD YELLOW STACK (Like "DEEP WEB" / "REDES SOCIALES")
  // ==========================================================================
  const lines = [
    { text: l1, color: "#facc15" },
    { text: l2, color: "#facc15" },
    ...(showThirdLine ? [{ text: num, color: "#ffffff" }] : []),
  ];

  return (
    <AbsoluteFill style={{ background: "#0b0f18", overflow: "hidden" }}>
      <V9ThumbFonts />
      <FullBleedIllustratedScene accent={pal.accent} accent2={pal.accent2} />

      {/* Natural Soft Left Vignette — keeps full-bleed scene rich while text pops 100% */}
      <AbsoluteFill
        style={{
          background: "linear-gradient(94deg, rgba(5,7,12,0.74) 0%, rgba(5,7,12,0.36) 40%, rgba(5,7,12,0.0) 66%)",
        }}
      />

      <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <OutlinedHeadline
          lines={lines}
          x={52}
          y={lines.length === 3 ? 128 : 195}
          maxWidth={555}
          maxFontSize={lines.length === 3 ? 124 : 146}
          lang={lang}
          rotateDeg={-2.5}
        />
      </svg>
    </AbsoluteFill>
  );
};
