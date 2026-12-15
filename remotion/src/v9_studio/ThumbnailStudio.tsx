// UNDERCURRENT V9 — 5 Radically Different High-CTR Viral Whiteboard Thumbnails (1280x720)
// STRICT ANTI-OVERLAP GEOMETRY:
// - ZERO strikethrough lines across words
// - ZERO clipped stamps or text crossing background seams
// - Dynamic character-count font scaling (`fitDisplaySize`) so long/short hooks always fit cleanly
// - Renders AI custom SVG drawings OR real Pixabay/Unsplash/Wikipedia photography!

import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import PLAN_RAW from "./v9_plan.json";
import { V9Plan } from "./types";
import { ptsToPath, roughArrow, roughEllipse, svgPathToPoints, transformStrokes } from "./vector_engine";
import { getSketchIcon } from "./icons";
import { MarkerHand } from "./HandRig";

const PLAN = PLAN_RAW as unknown as V9Plan;
const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

const impactFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si" ? "'V9Sinhala', sans-serif" : "'V9Impact', 'Oswald', Impact, sans-serif";
const handFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si" ? "'V9Sinhala', sans-serif" : "'V9Brush', 'V9Hand', cursive";

function fitDisplaySize(txt: string, maxPx: number, boxWidth: number, isSinhala: boolean): number {
  const len = Math.max(1, txt.length);
  const charFactor = isSinhala ? 0.72 : 0.56;
  const est = Math.floor(boxWidth / (len * charFactor));
  return Math.max(38, Math.min(maxPx, est));
}

const V9ThumbFonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Impact'; src: url('${staticFile("v9/fonts/Oswald-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V9Hand'; src: url('${staticFile("v9/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V9Brush'; src: url('${staticFile("v9/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v9/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

const HeroVectorArt: React.FC<{
  customPaths?: { d: string; color?: string; width?: number }[];
  iconName: string;
  cx: number;
  cy: number;
  size: number;
  ink: string;
  accent: string;
  accent2: string;
}> = ({ customPaths, iconName, cx, cy, size, ink, accent, accent2 }) => {
  if (Array.isArray(customPaths) && customPaths.length >= 2) {
    const ox = cx - size / 2;
    const oy = cy - size / 2;
    const sc = size / 400;
    return (
      <g>
        {customPaths.slice(0, 14).map((cp, i) => {
          const pts = svgPathToPoints(cp.d, ox, oy, sc);
          if (pts.length < 2) return null;
          const col = cp.color === "accent" ? accent : cp.color === "accent2" ? accent2 : ink;
          return <path key={i} d={ptsToPath(pts)} fill="none" stroke={col} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />;
        })}
      </g>
    );
  }
  const ic = getSketchIcon(iconName);
  const tr = transformStrokes(ic.strokes, cx, cy, size);
  const acc = new Set(ic.accentIdx || []);
  return (
    <g>
      {tr.map((pts, i) => (
        <path key={i} d={ptsToPath(pts)} fill="none" stroke={acc.has(i) ? accent : ink} strokeWidth={9.5} strokeLinecap="round" strokeLinejoin="round" />
      ))}
    </g>
  );
};

export const ThumbnailStudio: React.FC = () => {
  const pal = PLAN.palette;
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail;
  const colorUrl = th.hero_asset?.colorSrc ? staticFile(th.hero_asset.colorSrc) : null;
  const sketchUrl = th.hero_asset?.sketchSrc ? staticFile(th.hero_asset.sketchSrc) : null;

  // ==========================================================================
  // STYLE 1: CINEMATIC PHOTO <-> INK-SKETCH SPLIT (Full-Bleed Half Photo / Half Sketch!)
  // ==========================================================================
  if (th.style === "cinematic_photo_sketch_split") {
    const f1 = fitDisplaySize(th.line1, 86, 560, hasSinhala(th.line1));
    const f2 = fitDisplaySize(th.line2, 86, 560, hasSinhala(th.line2));
    return (
      <AbsoluteFill style={{ background: "#faf9f5", overflow: "hidden" }}>
        <V9ThumbFonts />
        {/* Right Half: Full-Bleed Real Sketch -> Color Transformation */}
        <div style={{ position: "absolute", left: 560, top: 0, width: 720, height: 720, overflow: "hidden" }}>
          {colorUrl ? (
            <>
              <Img src={colorUrl} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.16) saturate(1.2)" }} />
              {sketchUrl ? (
                <Img
                  src={sketchUrl}
                  style={{
                    position: "absolute",
                    inset: 0,
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    clipPath: "polygon(0 0, 48% 0, 26% 100%, 0 100%)",
                  }}
                />
              ) : null}
            </>
          ) : (
            <svg width={720} height={720} style={{ background: "#f4f1ea" }}>
              <HeroVectorArt customPaths={th.custom_paths} iconName={th.hero_icon} cx={380} cy={360} size={440} ink={pal.ink} accent={pal.accent} accent2={pal.accent2} />
            </svg>
          )}
        </div>

        {/* Left Dark Editorial Wedge (cleanly covers left 590px so text NEVER touches the photo seam!) */}
        <div
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            width: 630,
            height: 720,
            background: "linear-gradient(155deg, #0f172a 0%, #1e293b 100%)",
            clipPath: "polygon(0 0, 100% 0, 88% 100%, 0 100%)",
          }}
        />

        {/* Left Typography Stack (strictly inside x: 46..535 — zero seam collision!) */}
        <div style={{ position: "absolute", left: 46, top: 48, width: 495, display: "flex", flexDirection: "column", gap: 16 }}>
          <div style={{ alignSelf: "flex-start", background: pal.accent, color: "#ffffff", fontFamily: handFont(th.badge, lang), fontSize: 30, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
            {th.badge}
          </div>
          <div style={{ fontFamily: impactFont(th.line1, lang), fontSize: f1, lineHeight: 0.98, color: "#ffffff", marginTop: 6 }}>
            {th.line1}
          </div>
          <div style={{ fontFamily: impactFont(th.line2, lang), fontSize: f2, lineHeight: 0.98, color: "#fde047" }}>
            {th.line2}
          </div>
          <div style={{ marginTop: 18, alignSelf: "flex-start", background: "#ffffff", color: "#0f172a", border: `5px solid ${pal.accent}`, borderRadius: 14, padding: "8px 26px", fontFamily: impactFont(th.shock_number, lang), fontSize: 64, lineHeight: 1.0, boxShadow: "8px 8px 0px rgba(0,0,0,0.45)" }}>
            {th.shock_number}
          </div>
        </div>

        {/* Razor Accent Slash + Sharpie Hand */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <line x1={630} y1={0} x2={554} y2={720} stroke={pal.accent} strokeWidth={12} />
          <MarkerHand x={602} y={515} inkColor={pal.accent} scale={0.95} />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // STYLE 2: DARK SPOTLIGHT MYSTERY (Moody Obsidian + Glowing Spotlight Card!)
  // ==========================================================================
  if (th.style === "dark_spotlight_mystery") {
    const f1 = fitDisplaySize(th.line1, 88, 590, hasSinhala(th.line1));
    const f2 = fitDisplaySize(th.line2, 84, 590, hasSinhala(th.line2));
    return (
      <AbsoluteFill style={{ background: "radial-gradient(circle at 74% 48%, #263147 0%, #0b0f19 72%)", overflow: "hidden" }}>
        <V9ThumbFonts />
        {/* Left High-Contrast Typography */}
        <div style={{ position: "absolute", left: 52, top: 52, width: 610, display: "flex", flexDirection: "column", gap: 14 }}>
          <div style={{ alignSelf: "flex-start", background: "#fde047", color: "#0b0f19", fontFamily: handFont(th.badge, lang), fontSize: 30, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
            ★ {th.badge}
          </div>
          <div style={{ fontFamily: impactFont(th.line1, lang), fontSize: f1, lineHeight: 0.98, color: "#ffffff", marginTop: 8 }}>
            {th.line1}
          </div>
          <div style={{ fontFamily: impactFont(th.line2, lang), fontSize: f2, lineHeight: 0.98, color: pal.accent }}>
            {th.line2}
          </div>
          <div style={{ marginTop: 22, display: "flex", alignItems: "center", gap: 20 }}>
            <div style={{ background: pal.accent, color: "#ffffff", fontFamily: impactFont(th.shock_number, lang), fontSize: 66, lineHeight: 1.0, padding: "10px 26px", borderRadius: 12 }}>
              {th.shock_number}
            </div>
            <div style={{ fontFamily: handFont(th.right_tag, lang), fontSize: 34, color: "#cbd5e1", maxWidth: 260, lineHeight: 1.15 }}>
              {th.right_tag}
            </div>
          </div>
        </div>

        {/* Right Spotlight White Sketch Card */}
        <div style={{ position: "absolute", right: 52, top: 76, width: 510, height: 560, background: "#ffffff", borderRadius: 24, border: `6px solid #fde047`, boxShadow: "0 30px 80px rgba(0,0,0,0.75)", overflow: "hidden", transform: "rotate(2deg)", display: "flex", alignItems: "center", justifyContent: "center" }}>
          {sketchUrl ? (
            <Img src={sketchUrl} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          ) : (
            <svg width={460} height={460}>
              <HeroVectorArt customPaths={th.custom_paths} iconName={th.hero_icon} cx={230} cy={230} size={340} ink="#0f172a" accent={pal.accent} accent2={pal.accent2} />
            </svg>
          )}
        </div>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // STYLE 3: GIANT STAT PARADOX (Massive Circled Number + Clean Whiteboard!)
  // ==========================================================================
  if (th.style === "giant_stat_paradox") {
    const f1 = fitDisplaySize(th.line1, 78, 620, hasSinhala(th.line1));
    const circle = roughEllipse(365, 470, 290, 125, 19, 0.04);
    const arrow = roughArrow([645, 455], [755, 380], [860, 415], 23, 30);
    return (
      <AbsoluteFill style={{ background: "#faf9f5", overflow: "hidden" }}>
        <V9ThumbFonts />
        <Img src={staticFile("v9/whiteboard_tex.jpg")} style={{ position: "absolute", inset: 0, width: 1280, height: 720, objectFit: "cover", opacity: 0.6 }} />

        {/* Top Full-Width Clean Header Band */}
        <div style={{ position: "absolute", left: 54, top: 44, width: 690 }}>
          <div style={{ display: "inline-block", background: "#111827", color: "#fde047", fontFamily: handFont(th.badge, lang), fontSize: 30, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
            {th.badge}
          </div>
          <div style={{ marginTop: 12, fontFamily: impactFont(th.line1, lang), fontSize: f1, lineHeight: 1.0, color: "#111827" }}>
            {th.line1} {th.line2}
          </div>
        </div>

        {/* Bottom-Left Giant Circled Shock Number */}
        <div style={{ position: "absolute", left: 75, top: 375, width: 580, textAlign: "center" }}>
          <div style={{ fontFamily: impactFont(th.shock_number, lang), fontSize: hasSinhala(th.shock_number) ? 84 : 156, lineHeight: 0.95, color: pal.accent, textShadow: "5px 5px 0px #111827" }}>
            {th.shock_number}
          </div>
        </div>

        {/* Right Side Hero Sketch Illustration */}
        <div style={{ position: "absolute", right: 54, top: 96, width: 450, height: 530, background: "#ffffff", border: "6px solid #111827", borderRadius: 24, boxShadow: "14px 16px 0px #111827", overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center" }}>
          {colorUrl ? (
            <Img src={colorUrl} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          ) : (
            <svg width={420} height={420}>
              <HeroVectorArt customPaths={th.custom_paths} iconName={th.hero_icon} cx={210} cy={210} size={320} ink="#111827" accent={pal.accent} accent2={pal.accent2} />
            </svg>
          )}
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <path d={ptsToPath(circle)} fill="none" stroke={pal.accent} strokeWidth={10} strokeLinecap="round" />
          <path d={ptsToPath(arrow[0])} fill="none" stroke={pal.accent} strokeWidth={11} strokeLinecap="round" />
          <path d={ptsToPath(arrow[1])} fill="none" stroke={pal.accent} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
          <MarkerHand x={630} y={535} inkColor={pal.accent} scale={0.92} />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // STYLE 4: BEFORE / AFTER CONTRAST (Red Left Card vs Emerald Right Card!)
  // ==========================================================================
  const fLeft = fitDisplaySize(th.line1, 68, 490, hasSinhala(th.line1));
  const fRight = fitDisplaySize(th.line2, 68, 490, hasSinhala(th.line2));
  const midArrow = roughArrow([565, 360], [640, 315], [715, 360], 31, 30);

  return (
    <AbsoluteFill style={{ background: "#f4f1ea", padding: 38, boxSizing: "border-box", display: "flex", gap: 36 }}>
      <V9ThumbFonts />
      {/* LEFT CARD: The Trap / Illusion */}
      <div style={{ flex: 1, background: "#ffffff", border: "7px solid #111827", borderRadius: 24, boxShadow: "12px 14px 0px #111827", padding: "32px 36px", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        <div>
          <div style={{ display: "inline-block", background: "#111827", color: "#ffffff", fontFamily: handFont(th.left_tag, lang), fontSize: 30, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
            ✕ {th.left_tag || "THE ILLUSION"}
          </div>
          <div style={{ marginTop: 18, fontFamily: impactFont(th.line1, lang), fontSize: fLeft, lineHeight: 1.0, color: "#334155" }}>
            {th.line1}
          </div>
        </div>
        <div style={{ alignSelf: "center" }}>
          <svg width={320} height={270}>
            <HeroVectorArt iconName={th.hero_icon} cx={160} cy={135} size={230} ink="#475569" accent={pal.accent} accent2={pal.accent2} />
          </svg>
        </div>
      </div>

      {/* RIGHT CARD: The Shocking Reality */}
      <div style={{ flex: 1, background: "#fefce8", border: `7px solid ${pal.accent}`, borderRadius: 24, boxShadow: `12px 14px 0px ${pal.accent}`, padding: "32px 36px", display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        <div>
          <div style={{ display: "inline-block", background: pal.accent, color: "#ffffff", fontFamily: handFont(th.right_tag, lang), fontSize: 30, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
            ✓ {th.right_tag || "REALITY"}
          </div>
          <div style={{ marginTop: 18, fontFamily: impactFont(th.line2, lang), fontSize: fRight, lineHeight: 1.0, color: "#111827" }}>
            {th.line2}
          </div>
        </div>
        <div style={{ alignSelf: "center", background: "#fde047", border: "5px solid #111827", borderRadius: 16, padding: "12px 34px", fontFamily: impactFont(th.shock_number, lang), fontSize: hasSinhala(th.shock_number) ? 68 : 104, lineHeight: 0.98, color: pal.accent }}>
          {th.shock_number}
        </div>
      </div>

      <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <path d={ptsToPath(midArrow[0])} fill="none" stroke={pal.accent} strokeWidth={12} strokeLinecap="round" />
        <path d={ptsToPath(midArrow[1])} fill="none" stroke={pal.accent} strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" />
      </svg>
    </AbsoluteFill>
  );
};
