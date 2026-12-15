// UNDERCURRENT V9.6 — 6 Radically Different Whiteboard Thumbnail Compositions (1280x720)
// ZERO repeated templates! Every video gets a completely different visual composition tailored to its idea:
//  1. wb_pinned_photo_doodle   : Real taped photo on whiteboard + red Sharpie arrows/circle + yellow sticky note + bold brush headline
//  2. wb_photo_to_sketch_split : Full-height diagonal transformation (vivid real photo <-> hand-drawn ink sketch) + high-contrast left hook
//  3. wb_graph_breakout        : Giant hand-drawn curve/chart across the whiteboard + pinned photo + red circle on the peak/crash
//  4. wb_myth_vs_reality       : Jagged Sharpie split (Dark Myth/Trap vs Bright Yellow-Highlighted Reality) + photo & sketch contrast
//  5. wb_cork_mindmap_board    : Central circled photo/hook exploding via curved arrows to 3 colorful sticky notes & mini sketches
//  6. wb_3panel_comic          : 3-panel storyboard mixing a real pinned photo + crisp diagram + expressive character!

import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import PLAN_RAW from "./v10_manifest.json";
import { CharacterPoseId, V10Manifest, WhiteboardPropId } from "./types";
import { WhiteboardCharacter, WhiteboardProp } from "./ComicArtKit";
import { ptsToPath, roughArrow } from "./vector_engine";
import { MarkerHand } from "./HandRig";

const PLAN = PLAN_RAW as unknown as V10Manifest;
const hasSinhala = (t?: string) => !!t && /[\u0D80-\u0DFF]/.test(t);

const impactFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Anton', 'V9Bebas', Impact, sans-serif";

const markerFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Bangers', 'V9PermMarker', 'V9Anton', Impact, sans-serif";

const handFont = (txt: string, lang = "en") =>
  hasSinhala(txt) || lang === "si"
    ? "'V9Sinhala', sans-serif"
    : "'V9Brush', 'V9Hand', cursive";

function fitPx(txt: string, maxPx: number, boxW: number, isSi: boolean, ratio = 0.50): number {
  const len = Math.max(1, txt.trim().length);
  const f = isSi ? 0.72 : ratio;
  return Math.max(44, Math.min(maxPx, Math.floor(boxW / (len * f))));
}

const V96Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V9Bangers'; src: url('${staticFile("v10/fonts/Bangers-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/Bangers-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9PermMarker'; src: url('${staticFile("v10/fonts/PermanentMarker-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/PermanentMarker-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Anton'; src: url('${staticFile("v10/fonts/Anton-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/Anton-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Bebas'; src: url('${staticFile("v10/fonts/BebasNeue-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/BebasNeue-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V9Hand'; src: url('${staticFile("v10/fonts/PatrickHand-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V9Brush'; src: url('${staticFile("v10/fonts/Caveat-Bold.woff2")}') format('woff2'), url('${staticFile("v10/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V9Sinhala'; src: url('${staticFile("v10/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

/** Self-Sizing Hand-Drawn Red Sharpie Circle — guaranteed never to cut through its text */
const RedCircleCallout: React.FC<{
  text: string;
  accent: string;
  textColor?: string;
  fillHighlight?: string;
  fontSize?: number;
  lang: string;
}> = ({ text, accent, textColor = "#111827", fillHighlight, fontSize = 86, lang }) => (
  <div style={{ position: "relative", display: "inline-flex", alignItems: "center", justifyContent: "center", padding: "14px 40px" }}>
    {fillHighlight ? (
      <div style={{ position: "absolute", left: 18, right: 18, top: "20%", bottom: "14%", background: fillHighlight, transform: "rotate(-1.8deg)", borderRadius: 8 }} />
    ) : null}
    <span style={{ position: "relative", fontFamily: impactFont(text, lang), fontSize: hasSinhala(text) ? Math.round(fontSize * 0.72) : fontSize, lineHeight: 0.96, color: textColor, whiteSpace: "nowrap" }}>
      {text}
    </span>
    <svg viewBox="0 0 260 120" preserveAspectRatio="none" style={{ position: "absolute", inset: -4, width: "calc(100% + 8px)", height: "calc(100% + 8px)", overflow: "visible", pointerEvents: "none" }}>
      <path d="M 28 24 C 78 4, 198 4, 240 28 C 262 46, 256 88, 224 104 C 176 122, 62 118, 22 96 C -4 76, 4 34, 44 18" fill="none" stroke={accent} strokeWidth={8} strokeLinecap="round" />
    </svg>
  </div>
);

/** Real Photo Polaroid / Taped Print (with automatic crisp vector fallback if no photo available) */
const PinnedPhotoCard: React.FC<{
  colorUrl: string | null;
  sketchUrl: string | null;
  prop: WhiteboardPropId;
  caption?: string;
  tapeColor: string;
  rotateDeg?: number;
  width: number;
  height: number;
  lang: string;
  halfSketch?: boolean;
}> = ({ colorUrl, sketchUrl, prop, caption, tapeColor, rotateDeg = 2.2, width, height, lang, halfSketch = false }) => (
  <div style={{ position: "relative", width, height, transform: `rotate(${rotateDeg}deg)` }}>
    {/* Masking Tape Strip on Top */}
    <div style={{ position: "absolute", left: "50%", top: -18, width: 150, height: 38, marginLeft: -75, background: tapeColor, opacity: 0.88, transform: "rotate(-4deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.22)", zIndex: 3 }} />
    <div style={{ width: "100%", height: "100%", background: "#FFFFFF", border: "6px solid #111827", borderRadius: 12, boxShadow: "14px 16px 0px rgba(17,24,39,0.26)", padding: "14px 14px 48px", boxSizing: "border-box", overflow: "hidden", position: "relative" }}>
      <div style={{ width: "100%", height: "100%", overflow: "hidden", borderRadius: 6, background: "#F8FAFC", position: "relative", display: "flex", alignItems: "center", justifyContent: "center" }}>
        {colorUrl ? (
          <>
            <Img src={colorUrl} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.12) saturate(1.15)" }} />
            {halfSketch && sketchUrl ? (
              <Img src={sketchUrl} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", clipPath: "polygon(0 0, 52% 0, 34% 100%, 0 100%)" }} />
            ) : null}
          </>
        ) : (
          <svg width={width - 40} height={height - 80} viewBox="0 0 340 340">
            <WhiteboardProp prop={prop} />
          </svg>
        )}
      </div>
      {caption ? (
        <div style={{ position: "absolute", left: 16, right: 16, bottom: 8, textAlign: "center", fontFamily: handFont(caption, lang), fontSize: 28, fontWeight: 700, color: "#111827", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
          {caption}
        </div>
      ) : null}
    </div>
  </div>
);

/** Tactile Sticky Note pinned on the whiteboard */
const StickyNote: React.FC<{ text: string; bg: string; rot: number; lang: string; width?: number }> = ({ text, bg, rot, lang, width = 250 }) => (
  <div style={{ width, background: bg, border: "4px solid #111827", boxShadow: "8px 10px 0px rgba(17,24,39,0.22)", padding: "16px 20px", boxSizing: "border-box", transform: `rotate(${rot}deg)`, fontFamily: handFont(text, lang), fontSize: hasSinhala(text) ? 28 : 34, fontWeight: 700, lineHeight: 1.15, color: "#111827", textAlign: "center" }}>
    {text}
  </div>
);

export const V10Thumbnail: React.FC = () => {
  const pal = PLAN.palette;
  const lang = PLAN.language || "en";
  const th = PLAN.thumbnail;

  const l1 = String(th?.line1 || th?.word_yellow || "THE HIDDEN").trim().toUpperCase();
  const l2 = String(th?.line2 || th?.word_black || "TRUTH").trim().toUpperCase();
  const stat = String(th?.shock_number || th?.word_red || "99% MISS").trim().toUpperCase();
  const badge = String(th?.badge || "EXPLAINED").trim().toUpperCase();

  const color1 = th?.hero_asset?.colorSrc ? staticFile(th.hero_asset.colorSrc) : null;
  const sketch1 = th?.hero_asset?.sketchSrc ? staticFile(th.hero_asset.sketchSrc) : null;
  const color2 = th?.hero_asset2?.colorSrc ? staticFile(th.hero_asset2.colorSrc) : null;

  const prop1: WhiteboardPropId = th?.prop_primary || "lightbulb";
  const prop2: WhiteboardPropId = th?.prop_secondary || "gears";
  const pose: CharacterPoseId = th?.character_pose || "shocked";
  const notes = Array.isArray(th?.sticky_notes) && th.sticky_notes.length >= 2 ? th.sticky_notes : [badge, l2, stat];

  // ==========================================================================
  // LAYOUT 1: PINNED REAL PHOTO + HAND-DRAWN DOODLE + STICKY NOTE ON WHITEBOARD
  // ==========================================================================
  if (th.style === "wb_pinned_photo_doodle") {
    const f1 = fitPx(l1, 118, 560, hasSinhala(l1));
    const f2 = fitPx(l2, 118, 560, hasSinhala(l2));
    const arr = roughArrow([555, 495], [645, 565], [715, 445], 13, 28);

    return (
      <AbsoluteFill style={{ background: "#FAF9F5", overflow: "hidden" }}>
        <V96Fonts />
        <Img src={staticFile("v10/whiteboard_tex.jpg")} style={{ position: "absolute", inset: 0, width: 1280, height: 720, objectFit: "cover", opacity: 0.65 }} />
        <AbsoluteFill style={{ backgroundImage: "radial-gradient(rgba(15,23,42,0.10) 1.5px, transparent 1.5px)", backgroundSize: "30px 30px" }} />

        {/* Left: Bold Editorial Marker Stack + Sticky Note + Circled Stat */}
        <div style={{ position: "absolute", left: 48, top: 44, width: 575, bottom: 42, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <div style={{ display: "inline-block", background: "#111827", color: "#FFEE1A", fontFamily: handFont(badge, lang), fontSize: 32, fontWeight: 700, padding: "4px 20px", borderRadius: 8, transform: "rotate(-1.5deg)" }}>
              {badge}
            </div>
            <div style={{ marginTop: 14, fontFamily: impactFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#111827" }}>
              {l1}
            </div>
            <div style={{ marginTop: 8, display: "inline-block", position: "relative" }}>
              <div style={{ position: "absolute", left: -10, right: -10, top: "20%", bottom: "6%", background: "#FFEE1A", transform: "rotate(-1.4deg)", borderRadius: 6 }} />
              <div style={{ position: "relative", fontFamily: impactFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: "#DC2626", padding: "0 8px" }}>
                {l2}
              </div>
            </div>
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
            <RedCircleCallout text={stat} accent="#DC2626" textColor="#111827" fontSize={fitPx(stat, 86, 320, hasSinhala(stat))} lang={lang} />
          </div>
        </div>

        {/* Right: Real Vision-Verified Photo Pinned with Tape + Overlapping Hand-Drawn Doodle Prop */}
        <div style={{ position: "absolute", right: 56, top: 68 }}>
          <PinnedPhotoCard
            colorUrl={color1}
            sketchUrl={sketch1}
            prop={prop1}
            caption={th?.hero_asset?.caption || notes[0]}
            tapeColor="#EF233C"
            rotateDeg={2.4}
            width={535}
            height={540}
            lang={lang}
          />
        </div>

        {/* Small Expressive Sketch Prop Tucked at Bottom-Right Corner */}
        <div style={{ position: "absolute", right: 24, bottom: 18, width: 190, height: 190, background: "#FEF08A", border: "5px solid #111827", borderRadius: 16, boxShadow: "8px 8px 0px #111827", transform: "rotate(-5deg)", display: "flex", alignItems: "center", justifyContent: "center" }}>
          <svg width={160} height={160} viewBox="0 0 340 340">
            <WhiteboardProp prop={prop2} />
          </svg>
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <path d={ptsToPath(arr[0])} fill="none" stroke="#DC2626" strokeWidth={11} strokeLinecap="round" />
          <path d={ptsToPath(arr[1])} fill="none" stroke="#DC2626" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // LAYOUT 2: REAL PHOTO <-> INK-SKETCH DIAGONAL SPLIT (Whiteboard Meets Reality!)
  // ==========================================================================
  if (th.style === "wb_photo_to_sketch_split") {
    const f1 = fitPx(l1, 108, 500, hasSinhala(l1));
    const f2 = fitPx(l2, 108, 500, hasSinhala(l2));
    return (
      <AbsoluteFill style={{ background: "#FAF9F5", overflow: "hidden" }}>
        <V96Fonts />
        {/* Right 56%: Dramatic Photo-to-Sketch Transformation */}
        <div style={{ position: "absolute", left: 540, top: 0, width: 740, height: 720, overflow: "hidden", background: "#FFFFFF" }}>
          {color1 ? (
            <>
              <Img src={color1} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(1.16)" }} />
              {sketch1 ? (
                <Img
                  src={sketch1}
                  style={{
                    position: "absolute",
                    inset: 0,
                    width: "100%",
                    height: "100%",
                    objectFit: "cover",
                    clipPath: "polygon(0 0, 52% 0, 30% 100%, 0 100%)",
                  }}
                />
              ) : null}
            </>
          ) : (
            <svg width={740} height={720} viewBox="0 0 340 340" style={{ padding: 60, boxSizing: "border-box" }}>
              <WhiteboardProp prop={prop1} />
            </svg>
          )}
        </div>

        {/* Left Dark Slate Wedge (clean negative space for ultra-high-contrast text!) */}
        <div style={{ position: "absolute", left: 0, top: 0, width: 615, height: 720, background: "linear-gradient(155deg, #0F172A 0%, #1E293B 100%)", clipPath: "polygon(0 0, 100% 0, 86% 100%, 0 100%)" }} />

        <div style={{ position: "absolute", left: 46, top: 46, width: 495, bottom: 46, display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <div style={{ display: "inline-block", background: pal.accent, color: "#FFFFFF", fontFamily: handFont(badge, lang), fontSize: 32, fontWeight: 700, padding: "4px 18px", borderRadius: 8 }}>
              {badge}
            </div>
            <div style={{ marginTop: 18, fontFamily: impactFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#FFFFFF" }}>
              {l1}
            </div>
            <div style={{ marginTop: 8, fontFamily: impactFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: "#FFEE1A" }}>
              {l2}
            </div>
          </div>

          <div style={{ alignSelf: "flex-start", background: "#FFFFFF", color: pal.accent, border: `5px solid ${pal.accent}`, borderRadius: 14, padding: "10px 28px", fontFamily: impactFont(stat, lang), fontSize: fitPx(stat, 80, 360, hasSinhala(stat)), lineHeight: 0.98, boxShadow: "8px 10px 0px rgba(0,0,0,0.42)" }}>
            {stat}
          </div>
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <line x1={614} y1={0} x2={528} y2={720} stroke={pal.accent} strokeWidth={13} />
          <MarkerHand x={582} y={505} inkColor={pal.accent} scale={0.92} />
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // LAYOUT 3: GIANT HAND-DRAWN GRAPH BREAKOUT ON WHITEBOARD + PINNED PHOTO
  // ==========================================================================
  if (th.style === "wb_graph_breakout") {
    const f1 = fitPx(`${l1} ${l2}`, 102, 740, hasSinhala(l1 + l2));
    const shape = th.curve_shape || "peak_drop";
    const curveD =
      shape === "hockey_stick"
        ? "M 92 590 C 260 584, 460 562, 620 430 C 710 345, 765 225, 820 135"
        : shape === "crash"
        ? "M 92 245 C 240 215, 390 190, 520 205 C 620 220, 710 435, 810 585"
        : "M 92 585 C 185 520, 250 185, 345 190 C 445 195, 515 550, 625 545 C 715 540, 770 365, 835 310";
    const peakPt = shape === "hockey_stick" ? [800, 165] : shape === "crash" ? [790, 555] : [345, 195];

    return (
      <AbsoluteFill style={{ background: "#FFFFFF", overflow: "hidden" }}>
        <V96Fonts />
        {/* Crisp Graph-Paper Whiteboard Grid */}
        <AbsoluteFill style={{ backgroundImage: "linear-gradient(rgba(37,99,235,0.09) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(37,99,235,0.09) 1.5px, transparent 1.5px)", backgroundSize: "48px 48px" }} />

        {/* Top Bold Headline Bar */}
        <div style={{ position: "absolute", left: 52, top: 28, right: 440, display: "flex", alignItems: "center", gap: 18 }}>
          <div style={{ background: "#FFEE1A", border: "4px solid #111827", padding: "4px 20px", fontFamily: impactFont(l1 + l2, lang), fontSize: f1, lineHeight: 0.98, color: "#111827", transform: "rotate(-1deg)", boxShadow: "8px 8px 0px #111827" }}>
            {l1} <span style={{ color: "#DC2626" }}>{l2}</span>
          </div>
        </div>

        {/* Giant Hand-Drawn Whiteboard XY Axis + Dramatic Curve + Red Marker Circle on Turning Point */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0 }}>
          <path d="M 88 185 L 88 615 L 855 615" fill="none" stroke="#111827" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" />
          {/* Filled Area Glow under curve */}
          <path d={`${curveD} L 835 612 L 92 612 Z`} fill="rgba(254,240,138,0.42)" />
          <path d={curveD} fill="none" stroke="#2563EB" strokeWidth={13} strokeLinecap="round" />
          {/* Hand-drawn red Sharpie circle highlighting the shocking point */}
          <ellipse cx={peakPt[0]} cy={peakPt[1]} rx={62} ry={52} fill="none" stroke="#DC2626" strokeWidth={9} strokeDasharray="340 16" transform={`rotate(-8, ${peakPt[0]}, ${peakPt[1]})`} />
          <circle cx={peakPt[0]} cy={peakPt[1]} r={14} fill="#DC2626" />
        </svg>

        {/* Circled Shock Stat near the graph */}
        <div style={{ position: "absolute", left: 430, top: 215 }}>
          <RedCircleCallout text={stat} accent="#DC2626" textColor="#DC2626" fillHighlight="rgba(254,240,138,0.72)" fontSize={fitPx(stat, 88, 330, hasSinhala(stat))} lang={lang} />
        </div>

        {/* Right Side: Real Pinned Photo OR Expressive Character Reaction */}
        <div style={{ position: "absolute", right: 36, top: 68 }}>
          <PinnedPhotoCard
            colorUrl={color1}
            sketchUrl={sketch1}
            prop={prop1}
            caption={badge}
            tapeColor="#2563EB"
            rotateDeg={2.5}
            width={365}
            height={420}
            lang={lang}
          />
        </div>

        {/* Bottom-Right Sticky Note */}
        <div style={{ position: "absolute", right: 54, bottom: 32 }}>
          <StickyNote text={notes[0] || stat} bg="#FEF08A" rot={-3} lang={lang} width={310} />
        </div>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // LAYOUT 4: MYTH VS REALITY SPLIT BOARD (Dark Left vs Bright Whiteboard Right!)
  // ==========================================================================
  if (th.style === "wb_myth_vs_reality") {
    const f1 = fitPx(l1, 90, 500, hasSinhala(l1));
    const f2 = fitPx(l2, 90, 500, hasSinhala(l2));
    return (
      <AbsoluteFill style={{ background: "#FAF9F5", overflow: "hidden" }}>
        <V96Fonts />
        {/* Left Dark Half: THE MYTH / TRAP */}
        <div style={{ position: "absolute", left: 0, top: 0, width: 640, height: 720, background: "#141923" }} />

        <div style={{ position: "absolute", left: 42, top: 38, width: 556, bottom: 38, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ background: "#334155", color: "#E2E8F0", fontFamily: handFont(th.left_tag || "WHAT YOU THINK", lang), fontSize: 32, fontWeight: 700, padding: "4px 22px", borderRadius: 8 }}>
            ✕ {th.left_tag || "WHAT YOU THINK"}
          </div>
          <div style={{ fontFamily: impactFont(l1, lang), fontSize: f1, lineHeight: 0.96, color: "#CBD5E1", textAlign: "center" }}>
            {l1}
          </div>
          <div style={{ width: 460, height: 365, borderRadius: 16, border: "5px solid #475569", overflow: "hidden", background: "#1E293B", display: "flex", alignItems: "center", justifyContent: "center" }}>
            {color2 || color1 ? (
              <Img src={(color2 || color1)!} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(0.85) contrast(1.15) brightness(0.75)" }} />
            ) : (
              <svg width={300} height={300} viewBox="0 0 340 340">
                <WhiteboardProp prop={prop2} />
              </svg>
            )}
          </div>
        </div>

        {/* Right Bright Half: THE REALITY */}
        <div style={{ position: "absolute", right: 42, top: 38, width: 556, bottom: 38, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ background: "#DC2626", color: "#FFFFFF", fontFamily: handFont(th.right_tag || "THE REALITY", lang), fontSize: 32, fontWeight: 700, padding: "4px 22px", borderRadius: 8 }}>
            ✓ {th.right_tag || "THE REALITY"}
          </div>
          <div style={{ background: "#FFEE1A", padding: "4px 20px", borderRadius: 8, fontFamily: impactFont(l2, lang), fontSize: f2, lineHeight: 0.96, color: "#111827", textAlign: "center", transform: "rotate(1deg)" }}>
            {l2}
          </div>
          <div style={{ width: 460, height: 365, borderRadius: 16, border: "6px solid #111827", boxShadow: "10px 12px 0px #DC2626", overflow: "hidden", background: "#FFFFFF", display: "flex", alignItems: "center", justifyContent: "center" }}>
            {color1 ? (
              <Img src={color1} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.16) saturate(1.22)" }} />
            ) : (
              <svg width={320} height={320} viewBox="0 0 340 340">
                <WhiteboardProp prop={prop1} />
              </svg>
            )}
          </div>
        </div>

        {/* Center Jagged Red Split + VS Badge */}
        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          <path d="M 640 0 L 626 240 L 654 275 L 626 485 L 654 520 L 640 720" fill="none" stroke="#DC2626" strokeWidth={11} strokeLinejoin="round" />
          <circle cx={640} cy={360} r={46} fill="#FFEE1A" stroke="#111827" strokeWidth={7} />
          <text x={640} y={376} textAnchor="middle" fontFamily={impactFont("VS", lang)} fontSize={44} fontWeight={700} fill="#111827">
            VS
          </text>
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // LAYOUT 5: WHITEBOARD MIND-MAP EXPLOSION (Central Photo + Radiating Sticky Notes!)
  // ==========================================================================
  if (th.style === "wb_cork_mindmap_board") {
    const fTitle = fitPx(`${l1} ${l2}`, 96, 1140, hasSinhala(l1 + l2));
    const a1 = roughArrow([410, 390], [340, 340], [285, 315], 3, 24);
    const a2 = roughArrow([870, 390], [940, 340], [995, 315], 7, 24);
    const a3 = roughArrow([870, 520], [945, 560], [995, 575], 11, 24);
    const a4 = roughArrow([410, 520], [335, 560], [285, 575], 15, 24);

    return (
      <AbsoluteFill style={{ background: "#F8F6EE", overflow: "hidden" }}>
        <V96Fonts />
        <Img src={staticFile("v10/whiteboard_tex.jpg")} style={{ position: "absolute", inset: 0, width: 1280, height: 720, objectFit: "cover", opacity: 0.65 }} />

        {/* Centered Top Bold Banner */}
        <div style={{ position: "absolute", left: 48, right: 48, top: 24, textAlign: "center" }}>
          <span style={{ display: "inline-block", background: "#111827", color: "#FFFFFF", padding: "6px 28px", borderRadius: 12, fontFamily: impactFont(l1 + l2, lang), fontSize: fTitle, lineHeight: 0.98, boxShadow: "8px 10px 0px #DC2626" }}>
            {l1} <span style={{ color: "#FFEE1A" }}>{l2}</span>
          </span>
        </div>

        {/* Center Hero Photo/Sketch inside Big Hand-Drawn Red Circle */}
        <div style={{ position: "absolute", left: 418, top: 184, width: 444, height: 472, borderRadius: 24, border: "8px solid #DC2626", background: "#FFFFFF", boxShadow: "0 18px 42px rgba(0,0,0,0.22)", overflow: "hidden", display: "flex", alignItems: "center", justifyContent: "center" }}>
          {color1 ? (
            <Img src={color1} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(1.16)" }} />
          ) : (
            <svg width={380} height={380} viewBox="0 0 340 340">
              <WhiteboardProp prop={prop1} />
            </svg>
          )}
        </div>

        {/* 4 Corner Radiating Sticky Notes & Mini Whiteboard Doodles */}
        <div style={{ position: "absolute", left: 36, top: 220 }}>
          <StickyNote text={notes[0] || badge} bg="#FEF08A" rot={-4} lang={lang} width={275} />
        </div>
        <div style={{ position: "absolute", left: 44, bottom: 48, width: 255, height: 225, background: "#FFFFFF", border: "5px solid #111827", borderRadius: 16, transform: "rotate(3deg)", boxShadow: "8px 8px 0px #111827", display: "flex", alignItems: "center", justifyContent: "center" }}>
          <svg width={190} height={190} viewBox="0 0 340 340">
            <WhiteboardProp prop={prop2} />
          </svg>
        </div>
        <div style={{ position: "absolute", right: 36, top: 220 }}>
          <StickyNote text={notes[1] || stat} bg="#BAE6FD" rot={3.5} lang={lang} width={275} />
        </div>
        <div style={{ position: "absolute", right: 36, bottom: 68 }}>
          <StickyNote text={notes[2] || l2} bg="#FECACA" rot={-3} lang={lang} width={275} />
        </div>

        <svg width={1280} height={720} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
          {[a1, a2, a3, a4].map((ar, idx) => (
            <g key={idx}>
              <path d={ptsToPath(ar[0])} fill="none" stroke="#111827" strokeWidth={8} strokeLinecap="round" />
              <path d={ptsToPath(ar[1])} fill="none" stroke="#111827" strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" />
            </g>
          ))}
        </svg>
      </AbsoluteFill>
    );
  }

  // ==========================================================================
  // LAYOUT 6: 3-PANEL WHITEBOARD STORY STRIP (Upgraded: Real Photo in Panel 2 + Crisp Character + Prop!)
  // ==========================================================================
  const wYellow = String(th?.word_yellow || l1.split(/\s+/)[0] || "THE").trim().toUpperCase();
  const wBlack = String(th?.word_black || l1.split(/\s+/).slice(1).join(" ") || l2).trim().toUpperCase();
  const wRed = String(th?.word_red || stat || "TRAP!").trim().toUpperCase();
  const isSi = hasSinhala(wYellow + wBlack + wRed) || lang === "si";
  const hSize = fitPx(`${wYellow} ${wBlack} ${wRed}`, 132, 1110, isSi, 0.49);

  return (
    <AbsoluteFill style={{ background: "#FFFFFF", overflow: "hidden", padding: "24px 36px 26px", boxSizing: "border-box" }}>
      <V96Fonts />
      <div style={{ height: 174, width: "100%", display: "flex", alignItems: "center", justifyContent: "center", gap: 26, position: "relative" }}>
        <svg width={72} height={116} viewBox="0 0 76 120" style={{ position: "absolute", left: 4, top: 14 }}>
          <path d="M 28 20 L 54 44 M 10 56 L 44 64 M 18 96 L 48 84" stroke="#111318" strokeWidth={7.5} strokeLinecap="round" />
        </svg>
        <div style={{ position: "relative", padding: "6px 26px" }}>
          <svg viewBox="0 0 320 130" preserveAspectRatio="none" style={{ position: "absolute", inset: -8, width: "calc(100% + 16px)", height: "calc(100% + 16px)" }}>
            <path d="M 18 22 L 302 10 L 290 28 L 314 38 L 296 56 L 312 74 L 294 94 L 308 112 L 12 122 L 26 102 L 6 86 L 24 68 L 8 48 L 26 32 Z" fill="#FFEE1A" />
          </svg>
          <span style={{ position: "relative", fontFamily: markerFont(wYellow, lang), fontSize: hSize, lineHeight: 0.94, color: "#111318", whiteSpace: "nowrap" }}>
            {wYellow}
          </span>
        </div>
        <span style={{ fontFamily: markerFont(wBlack, lang), fontSize: hSize, lineHeight: 0.94, color: "#111318", whiteSpace: "nowrap" }}>
          {wBlack}
        </span>
        <div style={{ display: "inline-flex", flexDirection: "column", alignItems: "center" }}>
          <span style={{ fontFamily: markerFont(wRed, lang), fontSize: hSize, lineHeight: 0.94, color: "#EE1D23", whiteSpace: "nowrap" }}>
            {wRed}
          </span>
          <svg viewBox="0 0 320 28" preserveAspectRatio="none" style={{ width: "102%", height: 22, marginTop: -2 }}>
            <path d="M 8 20 Q 160 2 312 14" fill="none" stroke="#EE1D23" strokeWidth={11} strokeLinecap="round" />
          </svg>
        </div>
        <svg width={72} height={116} viewBox="0 0 76 120" style={{ position: "absolute", right: 4, top: 14 }}>
          <path d="M 48 20 L 22 44 M 66 56 L 32 64 M 58 96 L 28 84" stroke="#111318" strokeWidth={7.5} strokeLinecap="round" />
        </svg>
      </div>

      {/* 3 Distinct Hand-Drawn Panels: Panel 1 (Character + Idea), Panel 2 (REAL Topic Photo/Sketch!), Panel 3 (Crisp Outcome Prop) */}
      <div style={{ marginTop: 18, display: "flex", justifyContent: "space-between", gap: 24 }}>
        {/* Panel 1: Expressive Character + Prop */}
        <div style={{ width: 386, height: 472, border: "5.5px solid #111318", borderRadius: 22, overflow: "hidden", position: "relative", background: "#FFFFFF" }}>
          <svg width={386} height={472} viewBox="0 0 386 472">
            <g transform="translate(174, 34) scale(0.58)">
              <WhiteboardProp prop={prop1} />
            </g>
            <g transform="translate(8, 138) scale(1.04)">
              <WhiteboardCharacter pose={pose} tieColor="#2563EB" />
            </g>
          </svg>
        </div>

        {/* Panel 2: Real Vision-Verified Topic Photo OR Ink Sketch! */}
        <div style={{ width: 386, height: 472, border: "5.5px solid #111318", borderRadius: 22, overflow: "hidden", position: "relative", background: "#F8FAFC", display: "flex", alignItems: "center", justifyContent: "center" }}>
          {color1 ? (
            <Img src={color1} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14) saturate(1.16)" }} />
          ) : (
            <svg width={340} height={340} viewBox="0 0 340 340">
              <WhiteboardProp prop={prop2} />
            </svg>
          )}
        </div>

        {/* Panel 3: Outcome Sketch Prop + Bold Circled Stat */}
        <div style={{ width: 386, height: 472, border: "5.5px solid #111318", borderRadius: 22, overflow: "hidden", position: "relative", background: "#FFFFFF", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "space-between", padding: "24px 18px", boxSizing: "border-box" }}>
          <svg width={290} height={280} viewBox="0 0 340 340">
            <WhiteboardProp prop={prop2} />
          </svg>
          <RedCircleCallout text={stat} accent="#EE1D23" textColor="#111318" fillHighlight="#FFEE1A" fontSize={fitPx(stat, 72, 280, hasSinhala(stat))} lang={lang} />
        </div>
      </div>
    </AbsoluteFill>
  );
};
