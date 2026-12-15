// UNDERCURRENT V9.5 — 3-Panel Hand-Drawn Whiteboard Comic Thumbnail Studio
// Pixel-faithful to the bright white 3-panel whiteboard comic style:
//  - Top Row: [Yellow Highlighter Brush Word] + [Bold Black Marker Word] + [Red Marker Word + Red Underline] + Spark Lines!
//  - Bottom Row: 3 Hand-Drawn Rounded Comic Panels telling the video's exact visual story (1 -> 2 -> 3)
//  - 100% Razor-Sharp Vector Art + Studio Characters + Story-Specific AI SVGs (ZERO blurry AI faces / anime girls!)

import React from "react";
import { AbsoluteFill, staticFile } from "remotion";
import PLAN_RAW from "./v9_plan.json";
import { CharacterPoseId, ThumbPanelSpec, V9Plan, WhiteboardPropId } from "./types";
import { WhiteboardCharacter, WhiteboardProp } from "./ComicArtKit";

const PLAN = PLAN_RAW as unknown as V9Plan;
const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

const markerFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Bangers', 'V9PermMarker', 'V9Anton', Impact, sans-serif";

const V95ThumbFonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Bangers'; src: url('${staticFile("v9/fonts/Bangers-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/Bangers-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9PermMarker'; src: url('${staticFile("v9/fonts/PermanentMarker-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/PermanentMarker-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Anton'; src: url('${staticFile("v9/fonts/Anton-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/Anton-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v9/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

/** Compute unified font size so all 3 headline chunks sit on ONE massive clean horizontal line inside 1140px! */
function fitHeaderRow(w1: string, w2: string, w3: string, isSi: boolean): number {
  const totalChars = w1.length + w2.length + w3.length + 3;
  const charW = isSi ? 0.72 : 0.49; // Bangers is bold & condensed like FREE WHITEBOARD ANIMATION!
  const est = Math.floor(1110 / Math.max(8, totalChars * charW));
  return Math.max(66, Math.min(136, est));
}

/** Authentic Hand-Drawn Rounded Whiteboard Panel Frame (double-ink organic corners) */
const SketchPanelCard: React.FC<{
  panel: ThumbPanelSpec;
  idx: number;
  tieColor: string;
}> = ({ panel, idx, tieColor }) => {
  const hasCustomSvg = typeof panel.svg_elements === "string" && panel.svg_elements.trim().length > 30;
  const mode = panel.mode || (idx === 1 ? "diagram_center" : "character_prop");
  const pose: CharacterPoseId = panel.character || (idx === 0 ? "idea" : idx === 2 ? "celebrate" : "none");
  const prop: WhiteboardPropId = panel.prop || (idx === 0 ? "lightbulb" : idx === 1 ? "gears" : "chart_up_laptop");

  return (
    <div style={{ width: 386, height: 472, position: "relative", background: "#FFFFFF" }}>
      <svg width={386} height={472} viewBox="0 0 386 472" style={{ width: 386, height: 472, display: "block" }}>
        {/* Panel Inner Artwork */}
        <g clipPath={`url(#panelClip${idx})`}>
          {mode === "diagram_center" || pose === "none" ? (
            hasCustomSvg ? (
              <g transform="translate(13, 26)">
                <svg width={360} height={420} viewBox="0 0 360 420" dangerouslySetInnerHTML={{ __html: panel.svg_elements || "" }} />
              </g>
            ) : (
              <g transform="translate(23, 66)">
                <WhiteboardProp prop={prop} />
              </g>
            )
          ) : (
            /* Character on Left/Bottom + Story-Specific Prop on Top-Right / Right! */
            <>
              {/* Story Prop (AI custom SVG or crisp studio prop) in right/upper-right zone */}
              {hasCustomSvg ? (
                <g transform="translate(168, 22)">
                  <svg width={204} height={240} viewBox="0 0 360 420" dangerouslySetInnerHTML={{ __html: panel.svg_elements || "" }} />
                </g>
              ) : (
                <g transform="translate(174, 38) scale(0.58)">
                  <WhiteboardProp prop={prop} />
                </g>
              )}

              {/* Expressive Studio Whiteboard Character on Left/Bottom */}
              <g transform="translate(6, 136) scale(1.04)">
                <WhiteboardCharacter pose={pose} tieColor={tieColor} />
              </g>
            </>
          )}
        </g>

        <defs>
          <clipPath id={`panelClip${idx}`}>
            <rect x={8} y={8} width={370} height={456} rx={20} />
          </clipPath>
        </defs>

        {/* Crisp Hand-Drawn Double-Ink Rounded Border (matching image_3c0382.png!) */}
        <path
          d="M 28 8 Q 193 4 358 9 Q 379 10 378 30 Q 381 236 377 442 Q 376 464 356 464 Q 193 467 30 463 Q 9 462 9 442 Q 6 236 10 30 Q 10 9 28 8 Z"
          fill="none"
          stroke="#111318"
          strokeWidth={5.2}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <path
          d="M 24 10 Q 193 7 362 11"
          fill="none"
          stroke="#111318"
          strokeWidth={2.0}
          opacity={0.45}
        />
      </svg>
    </div>
  );
};

export const ThumbnailStudio: React.FC = () => {
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail;

  // Resolve the 3 punchy header parts cleanly
  const fallbackWords = `${th?.line1 || "WHY IDEAS"} ${th?.line2 || "WORK"}`.trim().split(/\s+/);
  const wYellow = String(th?.word_yellow || fallbackWords[0] || "WHY").trim().toUpperCase();
  const wBlack = String(th?.word_black || fallbackWords[1] || "YOUR BRAIN").trim().toUpperCase();
  const wRed = String(th?.word_red || fallbackWords.slice(2).join(" ") || "FALLS!").trim().toUpperCase();

  const isSi = hasSinhala(wYellow + wBlack + wRed) || lang === "si";
  const hSize = fitHeaderRow(wYellow, wBlack, wRed, isSi);

  const panels: ThumbPanelSpec[] =
    Array.isArray(th?.panels) && th.panels.length >= 3
      ? th.panels.slice(0, 3)
      : [
          { mode: "character_prop", character: "idea", prop: "lightbulb" },
          { mode: "diagram_center", character: "none", prop: "gears" },
          { mode: "character_prop", character: "celebrate", prop: "chart_up_laptop" },
        ];

  const tieColors = ["#2563EB", "#EF233C", "#22C55E"];

  return (
    <AbsoluteFill style={{ background: "#FFFFFF", overflow: "hidden", padding: "24px 36px 26px", boxSizing: "border-box" }}>
      <V95ThumbFonts />

      {/* TOP ROW: Iconic 3-Part Hand-Brushed Whiteboard Title (Yellow Brush + Black Ink + Red Underlined!) */}
      <div
        style={{
          height: 176,
          width: "100%",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          gap: 28,
          position: "relative",
        }}
      >
        {/* Top-Left Hand-Drawn Spark Bursts */}
        <svg width={76} height={120} viewBox="0 0 76 120" style={{ position: "absolute", left: 4, top: 14, pointerEvents: "none" }}>
          <path d="M 28 20 L 54 44 M 10 56 L 44 64 M 18 96 L 48 84" stroke="#111318" strokeWidth={7.5} strokeLinecap="round" />
        </svg>

        {/* WORD 1: Bold Black Marker on Jagged Neon Yellow Highlighter Brush Swatch! */}
        <div style={{ position: "relative", display: "inline-flex", alignItems: "center", justifyContent: "center", padding: "6px 28px" }}>
          <svg
            viewBox="0 0 320 130"
            preserveAspectRatio="none"
            style={{ position: "absolute", inset: -8, width: "calc(100% + 16px)", height: "calc(100% + 16px)", pointerEvents: "none" }}
          >
            <path
              d="M 18 22 L 302 10 L 290 28 L 314 38 L 296 56 L 312 74 L 294 94 L 308 112 L 12 122 L 26 102 L 6 86 L 24 68 L 8 48 L 26 32 Z"
              fill="#FFEE1A"
            />
          </svg>
          <span
            style={{
              position: "relative",
              fontFamily: markerFont(wYellow, lang),
              fontSize: hSize,
              lineHeight: 0.94,
              color: "#111318",
              letterSpacing: isSi ? "0.01em" : "0.03em",
              transform: "rotate(-2.2deg)",
              whiteSpace: "nowrap",
            }}
          >
            {wYellow}
          </span>
        </div>

        {/* WORD 2: Crisp Thick Black Marker */}
        <span
          style={{
            fontFamily: markerFont(wBlack, lang),
            fontSize: hSize,
            lineHeight: 0.94,
            color: "#111318",
            letterSpacing: isSi ? "0.01em" : "0.025em",
            whiteSpace: "nowrap",
          }}
        >
          {wBlack}
        </span>

        {/* WORD 3: Bold Crimson Red Marker + Curved Hand-Drawn Red Underline! */}
        <div style={{ position: "relative", display: "inline-flex", flexDirection: "column", alignItems: "center" }}>
          <span
            style={{
              fontFamily: markerFont(wRed, lang),
              fontSize: hSize,
              lineHeight: 0.94,
              color: "#EE1D23",
              letterSpacing: isSi ? "0.01em" : "0.025em",
              transform: "rotate(-1deg)",
              whiteSpace: "nowrap",
            }}
          >
            {wRed}
          </span>
          <svg
            viewBox="0 0 320 28"
            preserveAspectRatio="none"
            style={{ width: "102%", height: 22, marginTop: -2, overflow: "visible" }}
          >
            <path d="M 8 20 Q 160 2 312 14" fill="none" stroke="#EE1D23" strokeWidth={11} strokeLinecap="round" />
          </svg>
        </div>

        {/* Top-Right Hand-Drawn Spark Bursts */}
        <svg width={76} height={120} viewBox="0 0 76 120" style={{ position: "absolute", right: 4, top: 14, pointerEvents: "none" }}>
          <path d="M 48 20 L 22 44 M 66 56 L 32 64 M 58 96 L 28 84" stroke="#111318" strokeWidth={7.5} strokeLinecap="round" />
        </svg>
      </div>

      {/* BOTTOM ROW: 3 Hand-Drawn Whiteboard Story Comic Panels Side-by-Side! */}
      <div
        style={{
          marginTop: 18,
          display: "flex",
          flexDirection: "row",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 24,
        }}
      >
        {panels.map((pn, i) => (
          <SketchPanelCard key={i} panel={pn} idx={i} tieColor={tieColors[i % tieColors.length]} />
        ))}
      </div>
    </AbsoluteFill>
  );
};
