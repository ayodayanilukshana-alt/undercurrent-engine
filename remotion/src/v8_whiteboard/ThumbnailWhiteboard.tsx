// UNDERCURRENT V8.1 — High-CTR 1280x720 Viral Whiteboard Thumbnail Generator
// Built specifically for mobile click-through (After Skool / Veritasium / Infographics Show):
// - Zero PowerPoint bullet slides!
// - 4 distinct high-tension visual archetypes (`split_vs_dilemma`, `hero_arrow_secret`, `shock_stat_magnifier`, `iceberg_hidden_depth`)
// - Giant 3-word bold display typography + neon highlighter slash + red Sharpie circle + curved arrow
// - Dual-layer Ink-Sketch + Vivid Color Hero Subject + Artist Sharpie Hand!

import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import PLAN_RAW from "./v8_plan.json";
import { V8Plan } from "./types";
import { ptsToPath, roughArrow, roughEllipse, roughLine, roughRect, transformStrokes } from "./rough";
import { getHandIcon } from "./icons";
import { MarkerHand } from "./HandRig";

const PLAN = PLAN_RAW as unknown as V8Plan;
const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

const dispFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si" ? "'V8Sinhala', sans-serif" : "'V8Impact', 'Oswald', Impact, sans-serif";
const handFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si" ? "'V8Sinhala', sans-serif" : "'V8Brush', 'V8Hand', cursive";

const ThumbFonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V8Impact'; src: url('${staticFile("v8/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V8Hand'; src: url('${staticFile("v8/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V8Brush'; src: url('${staticFile("v8/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V8Sinhala'; src: url('${staticFile("v8/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

const SketchIconSVG: React.FC<{
  name: string;
  cx: number;
  cy: number;
  size: number;
  ink: string;
  accent: string;
  strokeWidth?: number;
}> = ({ name, cx, cy, size, ink, accent, strokeWidth = 8 }) => {
  const icon = getHandIcon(name);
  const transformed = transformStrokes(icon.strokes, cx, cy, size);
  const acc = new Set(icon.accentIdx || []);
  return (
    <g>
      {transformed.map((pts, i) => (
        <path
          key={i}
          d={ptsToPath(pts)}
          fill="none"
          stroke={acc.has(i) ? accent : ink}
          strokeWidth={strokeWidth}
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      ))}
    </g>
  );
};

export const ThumbnailWhiteboard: React.FC = () => {
  const theme = PLAN.theme;
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail || {
    archetype: "hero_arrow_secret",
    eyebrow: "THE HIDDEN TRUTH",
    hook_line1: "WHY YOUR BRAIN",
    hook_line2: "FALLS FOR THIS",
    accent_word: "99% TRAP",
    stat_badge: "37.78X",
    left_label: "WHAT YOU SEE",
    right_label: "REALITY",
    stamp_text: "EXPOSED",
    hero_icon: "brain",
    secondary_icon: "coins",
  };

  const heroColor = th.hero_asset?.colorSrc ? staticFile(th.hero_asset.colorSrc) : null;
  const heroSketch = th.hero_asset?.sketchSrc ? staticFile(th.hero_asset.sketchSrc) : null;

  // ==========================================================================
  // ARCHETYPE 1: SPLIT VS DILEMMA (Dark Left Side vs Bright Right Side + Jagged Split!)
  // ==========================================================================
  if (th.archetype === "split_vs_dilemma") {
    const arrow = roughArrow([385, 455], [560, 340], [740, 395], 7, 30);
    const circle = roughEllipse(975, 480, 235, 118, 9, 0.04);
    return (
      <AbsoluteFill style={{ background: "#faf8f2", overflow: "hidden" }}>
        <ThumbFonts />
        {/* Left Dark Contrast Half (slanted razor split at x ~ 610..550) */}
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            width: 635,
            height: 720,
            background: "linear-gradient(155deg, #111622 0%, #1e2638 100%)",
            clipPath: "polygon(0 0, 100% 0, 88% 100%, 0 100%)",
          }}
        />
        {/* Right Warm Whiteboard Paper Texture + Sunburst */}
        <Img
          src={staticFile("v8/whiteboard_tex.jpg")}
          style={{ position: "absolute", left: 560, top: 0, width: 720, height: 720, objectFit: "cover", opacity: 0.55 }}
        />

        {/* LEFT SIDE CONTENT: Muted / Losing Choice */}
        <div style={{ position: "absolute", left: 46, top: 44, width: 490 }}>
          <div style={{ display: "inline-block", background: "rgba(255,255,255,0.12)", color: "#cbd5e1", fontFamily: handFont(th.left_label, lang), fontSize: 32, padding: "4px 18px", borderRadius: 8 }}>
            {th.left_label || "OPTION A"}
          </div>
          <div style={{ marginTop: 18, fontFamily: dispFont(th.hook_line1, lang), fontSize: hasSinhala(th.hook_line1) ? 54 : 74, lineHeight: 0.98, color: "#94a3b8", textDecoration: "line-through", textDecorationColor: theme.accent, textDecorationThickness: 8 }}>
            {th.hook_line1}
          </div>
        </div>

        {/* Left Muted Sketch Icon */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0 }}>
          <SketchIconSVG name={th.secondary_icon || "money"} cx={255} cy={475} size={270} ink="#64748b" accent="#94a3b8" strokeWidth={8} />
        </svg>

        {/* RIGHT SIDE CONTENT: Vibrant Winning Payoff */}
        <div style={{ position: "absolute", left: 645, top: 38, right: 38, textAlign: "center" }}>
          <div style={{ display: "inline-block", background: theme.accent, color: "#ffffff", fontFamily: handFont(th.right_label, lang), fontSize: 32, fontWeight: 700, padding: "4px 20px", borderRadius: 8, transform: "rotate(1.5deg)" }}>
            {th.right_label || "THE REAL SECRET"}
          </div>
          <div style={{ marginTop: 14, fontFamily: dispFont(th.hook_line2, lang), fontSize: hasSinhala(th.hook_line2) ? 54 : 74, lineHeight: 0.98, color: "#111827" }}>
            {th.hook_line2}
          </div>
        </div>

        {/* Right Hero Icon + Giant Circled Payoff Number */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0 }}>
          <SketchIconSVG name={th.hero_icon || "coins"} cx={965} cy={315} size={230} ink="#111827" accent={theme.accent} strokeWidth={8} />
          {/* Jagged Divider Accent Line */}
          <path d="M 632 0 L 598 250 L 626 270 L 580 510 L 605 525 L 558 720" fill="none" stroke={theme.accent} strokeWidth={11} strokeLinejoin="round" />
          {/* Curved Red Arrow bridging Left -> Right */}
          <path d={ptsToPath(arrow[0])} fill="none" stroke={theme.accent} strokeWidth={10} strokeLinecap="round" />
          <path d={ptsToPath(arrow[1])} fill="none" stroke={theme.accent} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
          {/* Hand-drawn red Sharpie circle around shock stat */}
          <path d={ptsToPath(circle)} fill="none" stroke={theme.accent} strokeWidth={9} strokeLinecap="round" />
        </svg>

        {/* Giant Circled Stat on Bottom-Right */}
        <div style={{ position: "absolute", left: 735, top: 416, width: 480, textAlign: "center" }}>
          <div style={{ display: "inline-block", background: "#fde047", padding: "2px 22px", borderRadius: 10, transform: "rotate(-2deg)", fontFamily: dispFont(th.accent_word, lang), fontSize: hasSinhala(th.accent_word) ? 62 : 94, lineHeight: 1.0, color: theme.accent, textShadow: "3px 3px 0px #111827" }}>
            {th.accent_word || th.stat_badge}
          </div>
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <MarkerHand x={1155} y={555} inkColor={theme.accent} scale={0.95} />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // ARCHETYPE 2: SHOCK STAT MAGNIFIER (Dark Corner Diagonal + Giant Magnifying Glass!)
  // ==========================================================================
  if (th.archetype === "shock_stat_magnifier") {
    const circle = roughEllipse(345, 455, 255, 115, 14, 0.04);
    return (
      <AbsoluteFill style={{ background: "#faf9f5", overflow: "hidden" }}>
        <ThumbFonts />
        <Img src={staticFile("v8/whiteboard_tex.jpg")} style={{ position: "absolute", inset: 0, width: 1280, height: 720, objectFit: "cover", opacity: 0.55 }} />

        {/* Dramatic Dark Top-Left Corner Wedge */}
        <div style={{ position: "absolute", left: 0, top: 0, width: 760, height: 335, background: "#111827", clipPath: "polygon(0 0, 100% 0, 86% 100%, 0 100%)" }} />

        {/* Top-Left Giant Hook */}
        <div style={{ position: "absolute", left: 48, top: 34, width: 640 }}>
          <div style={{ display: "inline-block", background: theme.accent, color: "#fff", fontFamily: handFont(th.eyebrow, lang), fontSize: 28, fontWeight: 700, padding: "2px 16px", borderRadius: 6 }}>
            {th.eyebrow}
          </div>
          <div style={{ marginTop: 10, fontFamily: dispFont(th.hook_line1, lang), fontSize: hasSinhala(th.hook_line1) ? 56 : 78, lineHeight: 0.96, color: "#ffffff" }}>
            {th.hook_line1}
          </div>
          <div style={{ marginTop: 6, fontFamily: dispFont(th.hook_line2, lang), fontSize: hasSinhala(th.hook_line2) ? 52 : 68, lineHeight: 0.98, color: "#fde047" }}>
            {th.hook_line2}
          </div>
        </div>

        {/* Bottom-Left Huge Circled Stat + Rubber Stamp */}
        <div style={{ position: "absolute", left: 82, top: 382, width: 530, textAlign: "center" }}>
          <div style={{ fontFamily: dispFont(th.stat_badge, lang), fontSize: hasSinhala(th.stat_badge) ? 78 : 124, lineHeight: 0.95, color: theme.accent, textShadow: "4px 4px 0px #111827" }}>
            {th.stat_badge || th.accent_word}
          </div>
          <div style={{ marginTop: 14, display: "inline-block", border: `6px solid ${theme.accent}`, color: theme.accent, fontFamily: dispFont(th.stamp_text, lang), fontSize: 38, letterSpacing: "0.12em", padding: "4px 22px", transform: "rotate(-6deg)", background: "rgba(255,255,255,0.88)" }}>
            {th.stamp_text || "BRAIN TRAP"}
          </div>
        </div>

        {/* Right Side: Giant Hand-Drawn Magnifying Glass Zooming into Real Ink-Sketch/Color Hero! */}
        <div style={{ position: "absolute", left: 735, top: 105, width: 430, height: 430, borderRadius: "50%", overflow: "hidden", border: "16px solid #111827", boxShadow: "0 24px 55px rgba(0,0,0,0.28)", background: "#ffffff" }}>
          {heroColor ? (
            <Img src={heroColor} style={{ width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.16)", filter: "contrast(1.18) saturate(1.2)" }} />
          ) : (
            <svg width={430} height={430}>
              <SketchIconSVG name={th.hero_icon || "spotlight_eye"} cx={215} cy={215} size={290} ink="#111827" accent={theme.accent} strokeWidth={10} />
            </svg>
          )}
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          {/* Magnifying glass handle */}
          <line x1={1095} y1={475} x2={1225} y2={615} stroke="#111827" strokeWidth={34} strokeLinecap="round" />
          <line x1={1102} y1={482} x2={1218} y2={608} stroke={theme.accent} strokeWidth={16} strokeLinecap="round" />
          {/* Red Sharpie circle around stat */}
          <path d={ptsToPath(circle)} fill="none" stroke={theme.accent} strokeWidth={9} strokeLinecap="round" />
          <MarkerHand x={560} y={505} inkColor={theme.accent} scale={0.9} />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // ARCHETYPE 3 (DEFAULT): HERO ARROW SECRET (Classic Viral After Skool / Veritasium!)
  // ==========================================================================
  const arrow = roughArrow([555, 515], [685, 585], [815, 470], 11, 32);
  const circle = roughEllipse(330, 520, 265, 92, 19, 0.045);

  return (
    <AbsoluteFill style={{ background: theme.boardBg, overflow: "hidden" }}>
      <ThumbFonts />
      <Img src={staticFile("v8/whiteboard_tex.jpg")} style={{ position: "absolute", inset: 0, width: 1280, height: 720, objectFit: "cover", opacity: 0.6 }} />

      {/* Subtle Radial Sketch Sunburst Rays behind Right Hero Subject */}
      <svg width={1280} height={720} style={{ position: "absolute", inset: 0, opacity: 0.14 }}>
        {Array.from({ length: 18 }, (_, i) => {
          const a = (i / 18) * Math.PI * 2;
          return (
            <line
              key={i}
              x1={965 + Math.cos(a) * 140}
              y1={360 + Math.sin(a) * 140}
              x2={965 + Math.cos(a) * 620}
              y2={360 + Math.sin(a) * 620}
              stroke={theme.accent}
              strokeWidth={8}
            />
          );
        })}
      </svg>

      {/* LEFT SIDE (54%): Giant 3-Line High-Contrast Hook + Neon Yellow Highlighter Slash */}
      <div style={{ position: "absolute", left: 52, top: 44, width: 640, display: "flex", flexDirection: "column", gap: 10 }}>
        <div style={{ alignSelf: "flex-start", background: "#111827", color: "#fde047", fontFamily: handFont(th.eyebrow, lang), fontSize: 30, fontWeight: 700, padding: "4px 18px", borderRadius: 8, transform: "rotate(-1.5deg)" }}>
          ★ {th.eyebrow}
        </div>

        <div style={{ marginTop: 8, fontFamily: dispFont(th.hook_line1, lang), fontSize: hasSinhala(th.hook_line1) ? 62 : 94, lineHeight: 0.96, color: "#111827", textShadow: "3px 3px 0px rgba(0,0,0,0.08)" }}>
          {th.hook_line1}
        </div>

        <div style={{ fontFamily: dispFont(th.hook_line2, lang), fontSize: hasSinhala(th.hook_line2) ? 60 : 88, lineHeight: 0.96, color: "#111827" }}>
          {th.hook_line2}
        </div>

        {/* Highlighted Giant Accent Word / Number */}
        <div style={{ marginTop: 14, alignSelf: "flex-start", position: "relative" }}>
          <div style={{ position: "absolute", left: -12, right: -12, top: 14, bottom: 6, background: "#fde047", transform: "rotate(-2deg)", borderRadius: 8 }} />
          <div style={{ position: "relative", fontFamily: dispFont(th.accent_word, lang), fontSize: hasSinhala(th.accent_word) ? 66 : 102, lineHeight: 0.96, color: theme.accent, padding: "0 14px", textShadow: "3px 3px 0px #111827" }}>
            {th.accent_word}
          </div>
        </div>
      </div>

      {/* RIGHT SIDE (46%): Tilted Dual-Layer Sketch + Color Hero Card with Red Tape */}
      <div
        style={{
          position: "absolute",
          right: 48,
          top: 74,
          width: 510,
          height: 550,
          background: "#ffffff",
          border: "7px solid #111827",
          boxShadow: "16px 18px 0px #111827",
          transform: "rotate(2.4deg)",
          overflow: "hidden",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        {heroColor ? (
          <>
            <Img src={heroColor} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.15) saturate(1.18)" }} />
            {/* Half-sketch overlay blend on top-left corner for authentic whiteboard-meets-reality look! */}
            {heroSketch ? (
              <Img
                src={heroSketch}
                style={{
                  position: "absolute",
                  inset: 0,
                  width: "100%",
                  height: "100%",
                  objectFit: "cover",
                  clipPath: "polygon(0 0, 56% 0, 32% 100%, 0 100%)",
                }}
              />
            ) : null}
          </>
        ) : (
          <svg width={460} height={460}>
            <SketchIconSVG name={th.hero_icon || "brain"} cx={230} cy={230} size={340} ink="#111827" accent={theme.accent} strokeWidth={9} />
          </svg>
        )}

        {/* Slanted Stamp Badge in bottom-right of card */}
        <div style={{ position: "absolute", right: 18, bottom: 18, background: theme.accent, color: "#ffffff", border: "4px solid #111827", fontFamily: dispFont(th.stamp_text, lang), fontSize: 32, padding: "4px 16px", transform: "rotate(-6deg)" }}>
          {th.stamp_text || "THE TRUTH"}
        </div>
      </div>

      {/* Top Red Masking Tape Holding Hero Card */}
      <div style={{ position: "absolute", right: 220, top: 52, width: 175, height: 42, background: theme.accent, opacity: 0.88, transform: "rotate(-8deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.25)" }} />

      {/* Hand-Drawn Red Circle + Curved Arrow + Artist Sharpie Hand */}
      <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <path d={ptsToPath(circle)} fill="none" stroke={theme.accent} strokeWidth={9} strokeLinecap="round" />
        <path d={ptsToPath(arrow[0])} fill="none" stroke={theme.accent} strokeWidth={11} strokeLinecap="round" />
        <path d={ptsToPath(arrow[1])} fill="none" stroke={theme.accent} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
        <MarkerHand x={818} y={472} inkColor={theme.accent} scale={0.95} />
      </svg>
    </AbsoluteFill>
  );
};
