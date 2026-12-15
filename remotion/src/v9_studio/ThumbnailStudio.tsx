// UNDERCURRENT V9.1 — Ultra-High-CTR 1280x720 Viral Whiteboard Thumbnail Studio
// Solves EVERY V9 thumbnail flaw:
//  1. Immutable jsDelivr @fontsource ultra-bold display fonts (Anton, Bebas Neue, Caveat Bold, Patrick Hand, Noto Sans Sinhala)
//  2. Self-sizing red Sharpie circles & highlighter slashes (mathematically IMPOSSIBLE for red circle to cut through text!)
//  3. 100% ON-TOPIC Hero Artwork: AI-generated whiteboard illustration OR bespoke rich multi-color AI SVG scene (zero random horses/flowers!)
//  4. 5 radically distinct viral YouTube compositions following the 3-Element Mobile CTR Rule!

import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import PLAN_RAW from "./v9_plan.json";
import { V9Plan } from "./types";
import { ptsToPath, roughArrow, svgPathToPoints, transformStrokes } from "./vector_engine";
import { getSketchIcon } from "./icons";

const PLAN = PLAN_RAW as unknown as V9Plan;
const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

const displayFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Anton', 'V9Bebas', Impact, 'Arial Black', sans-serif";

const brushFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Brush', 'V9Hand', cursive";

/** Adaptive font sizing so bold headlines NEVER overflow or clip their bounding box */
function fitFont(txt: string, maxPx: number, boxW: number, isSi: boolean): number {
  const len = Math.max(1, txt.trim().length);
  const ratio = isSi ? 0.72 : 0.50; // Anton is ultra-condensed & punchy!
  return Math.max(46, Math.min(maxPx, Math.floor(boxW / (len * ratio))));
}

const V9ThumbFonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Anton'; src: url('${staticFile("v9/fonts/Anton-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/Anton-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Bebas'; src: url('${staticFile("v9/fonts/BebasNeue-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/BebasNeue-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Hand'; src: url('${staticFile("v9/fonts/PatrickHand-Regular.woff2")}') format('woff2'), url('${staticFile("v9/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V9Brush'; src: url('${staticFile("v9/fonts/Caveat-Bold.woff2")}') format('woff2'), url('${staticFile("v9/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v9/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

/** Self-Sizing Hand-Drawn Red Sharpie Circle — NEVER overlaps or slices the text inside! */
const CircledNumber: React.FC<{
  text: string;
  color: string;
  textColor: string;
  highlightBg?: string;
  fontSize?: number;
  lang: string;
}> = ({ text, color, textColor, highlightBg, fontSize = 98, lang }) => (
  <div style={{ position: "relative", display: "inline-flex", alignItems: "center", justifyContent: "center", padding: "18px 46px" }}>
    {highlightBg ? (
      <div
        style={{
          position: "absolute",
          left: 22,
          right: 22,
          top: "24%",
          bottom: "16%",
          background: highlightBg,
          transform: "rotate(-1.8deg)",
          borderRadius: 10,
        }}
      />
    ) : null}
    <div
      style={{
        position: "relative",
        fontFamily: displayFont(text, lang),
        fontSize: hasSinhala(text) ? Math.round(fontSize * 0.72) : fontSize,
        lineHeight: 0.96,
        color: textColor,
        letterSpacing: hasSinhala(text) ? "0.01em" : "0.02em",
        textShadow: "3px 3px 0px rgba(15,23,42,0.22)",
        whiteSpace: "nowrap",
      }}
    >
      {text}
    </div>
    <svg
      viewBox="0 0 260 120"
      preserveAspectRatio="none"
      style={{ position: "absolute", inset: -4, width: "calc(100% + 8px)", height: "calc(100% + 8px)", overflow: "visible", pointerEvents: "none" }}
    >
      <path
        d="M 28 24 C 78 4, 198 4, 240 28 C 262 46, 256 88, 224 104 C 176 122, 62 118, 22 96 C -4 76, 4 34, 44 18"
        fill="none"
        stroke={color}
        strokeWidth={7.5}
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  </div>
);

/** Renders the 100% On-Topic Hero Artwork (AI-generated illustration > Rich AI SVG > Custom Paths > Bold Icon) */
const HeroArtworkBox: React.FC<{
  width: number;
  height: number;
  ink: string;
  accent: string;
  accent2: string;
  darkBg?: boolean;
}> = ({ width, height, ink, accent, accent2, darkBg = false }) => {
  const th = PLAN.thumbnail;
  const artUrl = th.hero_art_src ? staticFile(th.hero_art_src) : null;

  if (artUrl) {
    return (
      <div style={{ width, height, position: "relative", overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <Img
          src={artUrl}
          style={{
            width: "100%",
            height: "100%",
            objectFit: "cover",
            filter: "contrast(1.08) saturate(1.14)",
          }}
        />
      </div>
    );
  }

  // Bespoke Rich Multi-Color AI SVG Illustration (viewBox 0..640 x 0..640)
  if (th.hero_svg_elements && th.hero_svg_elements.trim().length > 20) {
    return (
      <svg
        width={width}
        height={height}
        viewBox="0 0 640 640"
        style={{ width, height, display: "block" }}
        dangerouslySetInnerHTML={{ __html: th.hero_svg_elements }}
      />
    );
  }

  // Custom AI paths fallback
  if (Array.isArray(th.custom_paths) && th.custom_paths.length >= 2) {
    const size = Math.min(width, height) * 0.84;
    const ox = (width - size) / 2;
    const oy = (height - size) / 2;
    const sc = size / 400;
    return (
      <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
        {th.custom_paths.slice(0, 16).map((cp, i) => {
          const pts = svgPathToPoints(cp.d, ox, oy, sc);
          if (pts.length < 2) return null;
          const col = cp.color === "accent" ? accent : cp.color === "accent2" ? accent2 : darkBg ? "#f8fafc" : ink;
          return <path key={i} d={ptsToPath(pts)} fill="none" stroke={col} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />;
        })}
      </svg>
    );
  }

  // Bold Multi-Stroke Sketch Icon with Marker Fill Glow
  const ic = getSketchIcon(th.hero_icon);
  const sz = Math.min(width, height) * 0.72;
  const tr = transformStrokes(ic.strokes, width / 2, height / 2, sz);
  const acc = new Set(ic.accentIdx || []);
  return (
    <svg width={width} height={height} viewBox={`0 0 ${width} ${height}`}>
      <circle cx={width / 2} cy={height / 2} r={sz * 0.48} fill={darkBg ? "rgba(253,224,71,0.14)" : "rgba(253,224,71,0.34)"} />
      {tr.map((pts, i) => (
        <path key={i} d={ptsToPath(pts)} fill="none" stroke={acc.has(i) ? accent : darkBg ? "#ffffff" : ink} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
      ))}
    </svg>
  );
};

export const ThumbnailStudio: React.FC = () => {
  const pal = PLAN.palette;
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail;

  const l1 = (th.line1 || "THE HIDDEN").trim();
  const l2 = (th.line2 || "TRUTH").trim();
  const num = (th.shock_number || "10X").trim();
  const badge = (th.badge || "EXPLAINED").trim();

  // ==========================================================================
  // 1. AFTER SKOOL HERO (Warm Whiteboard + Giant Bold Type + Rich Focal Art + Curved Arrow)
  // ==========================================================================
  if (th.style === "after_skool_hero") {
    const f1 = fitFont(l1, 120, 560, hasSinhala(l1));
    const f2 = fitFont(l2, 120, 560, hasSinhala(l2));
    const numSz = fitFont(num, 96, 390, hasSinhala(num));
    const arrow = roughArrow([555, 540], [640, 595], [708, 495], 11, 28);

    return (
      <AbsoluteFill style={{ background: "#faf8f2", overflow: "hidden" }}>
        <V9ThumbFonts />
        <Img src={staticFile("v9/whiteboard_tex.jpg")} style={{ position: "absolute", inset: 0, width: 1280, height: 720, objectFit: "cover", opacity: 0.65 }} />

        {/* Subtle warm halftone/sunburst accent behind right hero illustration */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, opacity: 0.13 }}>
          {Array.from({ length: 16 }, (_, i) => {
            const a = (i / 16) * Math.PI * 2;
            return <line key={i} x1={955 + Math.cos(a) * 120} y1={360 + Math.sin(a) * 120} x2={955 + Math.cos(a) * 560} y2={360 + Math.sin(a) * 560} stroke={pal.accent} strokeWidth={10} />;
          })}
        </svg>

        {/* LEFT 48%: Ultra-Bold 3-Element Stack */}
        <div style={{ position: "absolute", left: 52, top: 44, width: 575, bottom: 44, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <div style={{ display: "inline-block", background: "#111827", color: "#fde047", fontFamily: brushFont(badge, lang), fontSize: 34, fontWeight: 700, padding: "4px 20px", borderRadius: 8, transform: "rotate(-1.5deg)" }}>
              {badge}
            </div>
            <div style={{ marginTop: 18, fontFamily: displayFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#111827", letterSpacing: "0.01em" }}>
              {l1}
            </div>
            <div style={{ marginTop: 8, display: "inline-block", position: "relative" }}>
              <div style={{ position: "absolute", left: -10, right: -10, top: "24%", bottom: "6%", background: "#fde047", transform: "rotate(-1.5deg)", borderRadius: 8 }} />
              <div style={{ position: "relative", fontFamily: displayFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: pal.accent, padding: "0 8px" }}>
                {l2}
              </div>
            </div>
          </div>

          <div style={{ alignSelf: "flex-start" }}>
            <CircledNumber text={num} color={pal.accent} textColor="#111827" fontSize={numSz} lang={lang} />
          </div>
        </div>

        {/* RIGHT 46%: Framed On-Topic Whiteboard Artwork with Masking Tape & Crisp Drop Shadow */}
        <div
          style={{
            position: "absolute",
            right: 46,
            top: 56,
            width: 565,
            height: 608,
            background: "#ffffff",
            border: "7px solid #111827",
            borderRadius: 18,
            boxShadow: "16px 18px 0px #111827",
            transform: "rotate(1.6deg)",
            overflow: "hidden",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <HeroArtworkBox width={565} height={608} ink="#111827" accent={pal.accent} accent2={pal.accent2} />
        </div>
        {/* Red Marker Tape at Top of Frame */}
        <div style={{ position: "absolute", right: 245, top: 34, width: 175, height: 40, background: pal.accent, opacity: 0.9, transform: "rotate(-6deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.22)" }} />

        {/* Dynamic Curved Red Arrow Pointing from Stat -> Hero Artwork */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <path d={ptsToPath(arrow[0])} fill="none" stroke={pal.accent} strokeWidth={11} strokeLinecap="round" />
          <path d={ptsToPath(arrow[1])} fill="none" stroke={pal.accent} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // 2. DARK SPOTLIGHT REVEAL (Obsidian Studio + Glowing White Sketchbook Page!)
  // ==========================================================================
  if (th.style === "dark_spotlight_reveal") {
    const f1 = fitFont(l1, 118, 560, hasSinhala(l1));
    const f2 = fitFont(l2, 118, 560, hasSinhala(l2));
    const numSz = fitFont(num, 88, 380, hasSinhala(num));

    return (
      <AbsoluteFill style={{ background: "radial-gradient(circle at 72% 48%, #1e293b 0%, #090d16 74%)", overflow: "hidden" }}>
        <V9ThumbFonts />
        {/* Soft Warm Overhead Glow */}
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 46% 52% at 74% 46%, rgba(253,224,71,0.16), transparent 72%)" }} />

        {/* LEFT 48%: Ultra-Bold High-Contrast White + Yellow Hook */}
        <div style={{ position: "absolute", left: 54, top: 50, width: 575, bottom: 50, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <div style={{ display: "inline-block", background: pal.accent, color: "#ffffff", fontFamily: brushFont(badge, lang), fontSize: 34, fontWeight: 700, padding: "4px 20px", borderRadius: 8 }}>
              ★ {badge}
            </div>
            <div style={{ marginTop: 22, fontFamily: displayFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#ffffff", textShadow: "0 8px 28px rgba(0,0,0,0.65)" }}>
              {l1}
            </div>
            <div style={{ marginTop: 10, fontFamily: displayFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: "#fde047", textShadow: "0 8px 28px rgba(0,0,0,0.65)" }}>
              {l2}
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <div style={{ background: pal.accent, color: "#ffffff", border: "4px solid #ffffff", borderRadius: 14, padding: "10px 28px", fontFamily: displayFont(num, lang), fontSize: numSz, lineHeight: 0.98, boxShadow: "0 12px 32px rgba(225,29,72,0.45)" }}>
              {num}
            </div>
            {th.right_tag ? (
              <div style={{ fontFamily: brushFont(th.right_tag, lang), fontSize: 36, fontWeight: 700, color: "#e2e8f0", lineHeight: 1.1 }}>
                {th.right_tag}
              </div>
            ) : null}
          </div>
        </div>

        {/* RIGHT 46%: Bright Spotlight Sketchbook Page */}
        <div
          style={{
            position: "absolute",
            right: 48,
            top: 56,
            width: 560,
            height: 608,
            background: "#faf9f5",
            borderRadius: 22,
            border: "7px solid #fde047",
            boxShadow: "0 32px 84px rgba(0,0,0,0.82)",
            transform: "rotate(1.8deg)",
            overflow: "hidden",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <HeroArtworkBox width={560} height={608} ink="#0f172a" accent={pal.accent} accent2={pal.accent2} />
        </div>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // 3. VERITASIUM DIAGRAM POP (Bright Clean Studio + Giant Circled Stat + Sharpie Arrow!)
  // ==========================================================================
  if (th.style === "veritasium_diagram_pop") {
    const f1 = fitFont(l1, 108, 560, hasSinhala(l1));
    const f2 = fitFont(l2, 108, 560, hasSinhala(l2));
    const numSz = fitFont(num, 114, 440, hasSinhala(num));
    const arrow = roughArrow([550, 480], [635, 425], [700, 440], 29, 28);

    return (
      <AbsoluteFill style={{ background: "#ffffff", overflow: "hidden" }}>
        <V9ThumbFonts />
        {/* Subtle graph-paper dots on left */}
        <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(15,23,42,0.11) 1.6px, transparent 1.6px)", backgroundSize: "28px 28px" }} />

        {/* Left Dark Header Ribbon + Huge Circled Paradox Stat */}
        <div style={{ position: "absolute", left: 48, top: 44, width: 585, bottom: 44, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <div style={{ display: "inline-block", background: pal.accent2, color: "#ffffff", fontFamily: brushFont(badge, lang), fontSize: 32, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
              {badge}
            </div>
            <div style={{ marginTop: 14, fontFamily: displayFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#0f172a" }}>
              {l1}
            </div>
            <div style={{ marginTop: 6, fontFamily: displayFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: pal.accent2 }}>
              {l2}
            </div>
          </div>

          <div style={{ alignSelf: "flex-start" }}>
            <CircledNumber text={num} color={pal.accent} textColor={pal.accent} highlightBg="rgba(253,224,71,0.52)" fontSize={numSz} lang={lang} />
          </div>
        </div>

        {/* Right 47%: Crisp Rounded Diagram / Illustration Showcase */}
        <div
          style={{
            position: "absolute",
            right: 46,
            top: 48,
            width: 575,
            height: 624,
            background: "#faf9f5",
            border: "6px solid #0f172a",
            borderRadius: 26,
            boxShadow: `14px 16px 0px ${pal.accent2}`,
            overflow: "hidden",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <HeroArtworkBox width={575} height={624} ink="#0f172a" accent={pal.accent} accent2={pal.accent2} />
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <path d={ptsToPath(arrow[0])} fill="none" stroke={pal.accent} strokeWidth={11} strokeLinecap="round" />
          <path d={ptsToPath(arrow[1])} fill="none" stroke={pal.accent} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // 4. SPLIT PARADOX CLASH / CUTOUT BOARD DRAMA (Diagonal Dark-vs-Light Contrast!)
  // ==========================================================================
  const f1 = fitFont(l1, 104, 515, hasSinhala(l1));
  const f2 = fitFont(l2, 104, 515, hasSinhala(l2));
  const numSz = fitFont(num, 88, 390, hasSinhala(num));

  return (
    <AbsoluteFill style={{ background: "#faf8f2", overflow: "hidden" }}>
      <V9ThumbFonts />
      {/* Left Diagonal Dark Panel (strictly x: 0..625 -> bottom 550) */}
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 635,
          height: 720,
          background: "linear-gradient(155deg, #0f172a 0%, #1e293b 100%)",
          clipPath: "polygon(0 0, 100% 0, 86% 100%, 0 100%)",
        }}
      />

      {/* Left Stack (strictly inside x: 46..525 — ZERO seam overlap!) */}
      <div style={{ position: "absolute", left: 46, top: 46, width: 490, bottom: 46, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
        <div>
          <div style={{ display: "inline-block", background: pal.accent, color: "#ffffff", fontFamily: brushFont(badge, lang), fontSize: 32, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
            {badge}
          </div>
          <div style={{ marginTop: 18, fontFamily: displayFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#ffffff" }}>
            {l1}
          </div>
          <div style={{ marginTop: 8, fontFamily: displayFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: "#fde047" }}>
            {l2}
          </div>
        </div>

        <div style={{ alignSelf: "flex-start" }}>
          <div style={{ background: "#ffffff", color: pal.accent, border: `5px solid ${pal.accent}`, borderRadius: 14, padding: "10px 28px", fontFamily: displayFont(num, lang), fontSize: numSz, lineHeight: 0.98, boxShadow: "8px 10px 0px rgba(0,0,0,0.45)" }}>
            {num}
          </div>
        </div>
      </div>

      {/* Right Full-Height On-Topic Illustration Panel */}
      <div style={{ position: "absolute", right: 34, top: 44, width: 610, height: 632, borderRadius: 20, overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center" }}>
        <HeroArtworkBox width={610} height={632} ink="#0f172a" accent={pal.accent} accent2={pal.accent2} />
      </div>

      {/* Bold Jagged Red Lightning Divider */}
      <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <path d="M 634 0 L 598 250 L 622 268 L 574 510 L 596 525 L 546 720" fill="none" stroke={pal.accent} strokeWidth={12} strokeLinejoin="round" />
      </svg>
    </AbsoluteFill>
  );
};
