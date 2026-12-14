// UNDERCURRENT V7 — Styles 1..6 (Radically Distinct Native Visual Renderers)
// 1. whiteboard_sketch  2. kinetic_motion  3. vector_character
// 4. cinema_doc_broll   5. isometric_3d    6. dark_mood_edit
// STRICT RULE: All hooks live at the top of every component before any conditional return.

import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile } from "remotion";
import { MapData, StyleTheme, V7Beat } from "../types";
import { RollNum, clamp, easeOut, hasSinhala, pickFont, safeImg, useBeatClock } from "../core";

export interface StyleRenderProps {
  beat: V7Beat;
  beatIndex: number;
  totalBeats: number;
  style: StyleTheme;
  language: string;
  mapData: MapData;
}

// ============================================================================
// STYLE 1: WHITEBOARD / SKETCH ANIMATION (Bright White Board + Hand-Drawn SVG!)
// ============================================================================
export const WhiteboardSketchRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const draw1 = interpolate(localS, [0.05, Math.min(0.95, durS * 0.45)], [0, 1], { ...clamp, easing: easeOut });
  const draw2 = interpolate(localS, [0.35, Math.min(1.45, durS * 0.78)], [0, 1], { ...clamp, easing: easeOut });
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 180, mass: 0.7 } });

  const imgSrc = safeImg(beat.photo?.src);
  const items = beat.items && beat.items.length > 0 ? beat.items.slice(0, 4) : [
    { label: "STEP 1", value: 35, display: "35%" },
    { label: "STEP 2", value: 88, display: "88%", highlight: true },
  ];
  const maxV = Math.max(1, ...items.map((it) => Number(it.value) || 1));

  // Marker pen tip following the underline stroke
  const penX = 140 + draw1 * 920;
  const penY = 236 + Math.sin(draw1 * 18) * 3;

  return (
    <AbsoluteFill style={{ background: "#fafaf6", color: "#1c222b", overflow: "hidden" }}>
      {/* Subtle whiteboard sheen & dot grid */}
      <AbsoluteFill
        style={{
          backgroundImage: "radial-gradient(rgba(28,34,43,0.11) 1.5px, transparent 1.5px)",
          backgroundSize: "36px 36px",
        }}
      />
      {/* Top sketched badge + hand-written headline */}
      <div style={{ position: "absolute", left: 110, right: 110, top: 68 }}>
        {beat.badge ? (
          <div style={{ display: "inline-block", border: `3px solid ${style.accent}`, borderRadius: 12, padding: "4px 18px", fontFamily: pickFont(beat.badge, "hand", language), fontSize: 28, fontWeight: 700, color: style.accent, transform: "rotate(-1.2deg)", marginBottom: 10 }}>
            {beat.badge}
          </div>
        ) : null}
        <div style={{ fontFamily: pickFont(beat.headline, "hand", language), fontSize: hasSinhala(beat.headline) ? 62 : 78, lineHeight: 1.08, fontWeight: 700, color: "#1a202c", opacity: pop }}>
          {beat.headline}
        </div>
      </div>

      {/* Animated Hand-Drawn Underline + Moving Dry-Erase Marker Nib */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <path
          d="M 115 242 Q 520 232 980 246 Q 1120 250 1240 238"
          fill="none"
          stroke={style.accent}
          strokeWidth={7}
          strokeLinecap="round"
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - draw1}
        />
        {/* Hand-drawn sketchy frame around main visual area */}
        <path
          d="M 110 300 L 1160 296 L 1165 865 L 106 870 Z"
          fill="rgba(255,255,255,0.75)"
          stroke="#1e293b"
          strokeWidth={5}
          strokeLinejoin="round"
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - draw1}
        />
        {/* Hand-drawn doodle arrow pointing to right column */}
        <path
          d="M 1190 540 Q 1245 510 1295 545 M 1272 522 L 1298 546 L 1268 562"
          fill="none"
          stroke={style.accent2}
          strokeWidth={6}
          strokeLinecap="round"
          pathLength={1}
          strokeDasharray="1 1"
          strokeDashoffset={1 - draw2}
        />
        {/* Animated dry-erase marker pen body when drawing */}
        {draw1 < 0.98 ? (
          <g transform={`translate(${penX.toFixed(1)}, ${penY.toFixed(1)}) rotate(-38)`}>
            <polygon points="0,0 16,-8 16,8" fill={style.accent} />
            <rect x={16} y={-10} width={110} height={20} rx={4} fill="#f1f5f9" stroke="#1e293b" strokeWidth={3} />
            <rect x={95} y={-10} width={31} height={20} rx={3} fill={style.accent} />
          </g>
        ) : null}
      </svg>

      {/* Main Whiteboard Content Canvas (Left Box) */}
      <div style={{ position: "absolute", left: 136, top: 324, width: 1000, height: 516, display: "flex", alignItems: "center", justifyContent: "center" }}>
        {beat.role === "stat_shock" ? (
          <div style={{ textAlign: "center" }}>
            <div style={{ fontFamily: pickFont(beat.metric_unit || "", "hand", language), fontSize: 158, fontWeight: 700, color: style.accent, lineHeight: 1.0 }}>
              <RollNum from={beat.metric_from ?? 0} to={beat.metric_to ?? 95} localS={localS} dur={Math.min(1.0, durS * 0.55)} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
            </div>
            <div style={{ fontFamily: pickFont(beat.metric_unit || "", "hand", language), fontSize: 46, color: "#1e293b", marginTop: 14 }}>
              {beat.metric_unit || beat.subtext}
            </div>
          </div>
        ) : beat.role === "comparison" || beat.role === "concept_diagram" ? (
          <div style={{ width: "100%", padding: "12px 24px", display: "flex", flexDirection: "column", gap: 26 }}>
            {items.map((it, idx) => {
              const bp = interpolate(localS, [0.18 + idx * 0.14, 0.78 + idx * 0.14], [0, 1], { ...clamp, easing: easeOut });
              const wPct = Math.max(10, (Number(it.value) / maxV) * 100) * bp;
              const col = it.highlight ? style.accent : style.accent2;
              return (
                <div key={idx}>
                  <div style={{ display: "flex", justifyContent: "space-between", fontFamily: pickFont(it.label, "hand", language), fontSize: 34, fontWeight: 700, color: "#1e293b", marginBottom: 6 }}>
                    <span>{it.label}</span>
                    <span style={{ color: col }}>{it.display || String(it.value)}</span>
                  </div>
                  <div style={{ height: 38, border: "3px solid #1e293b", borderRadius: 8, overflow: "hidden", background: "#fff" }}>
                    <div style={{ height: "100%", width: `${wPct.toFixed(1)}%`, background: col, opacity: 0.85 }} />
                  </div>
                </div>
              );
            })}
          </div>
        ) : imgSrc ? (
          <div style={{ width: "100%", height: "100%", position: "relative", overflow: "hidden", borderRadius: 6, opacity: pop }}>
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.12) saturate(0.85)" }} />
          </div>
        ) : (
          <svg width={760} height={420} viewBox="0 0 760 420">
            {/* Hand-drawn lightbulb + gears concept doodle */}
            <circle cx={240} cy={190} r={96} fill="none" stroke="#1e293b" strokeWidth={6} strokeDasharray="14 8" opacity={draw1} />
            <circle cx={240} cy={190} r={34} fill="none" stroke={style.accent} strokeWidth={5} opacity={draw2} />
            <path d="M 460 260 C 460 170 590 170 590 260 C 590 300 555 310 555 340 L 495 340 C 495 310 460 300 460 260 Z" fill="rgba(250,204,21,0.35)" stroke="#1e293b" strokeWidth={6} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
            <line x1={495} y1={360} x2={555} y2={360} stroke="#1e293b" strokeWidth={6} opacity={draw2} />
          </svg>
        )}
      </div>

      {/* Right Sketched Sticky Note / Explanation Box */}
      <div
        style={{
          position: "absolute",
          left: 1320,
          top: 320,
          width: 495,
          minHeight: 420,
          background: "#fef9c3",
          border: "4px solid #1e293b",
          boxShadow: "10px 10px 0px rgba(30,41,59,0.22)",
          padding: "36px 38px",
          boxSizing: "border-box",
          transform: `rotate(${(1.8 - (1 - pop) * 6).toFixed(2)}deg)`,
          opacity: pop,
        }}
      >
        <div style={{ fontFamily: pickFont(beat.subtext, "hand", language), fontSize: hasSinhala(beat.subtext) ? 34 : 42, lineHeight: 1.35, color: "#1e293b", fontWeight: 700 }}>
          {beat.subtext || beat.caption}
        </div>
        {beat.highlight_phrase ? (
          <div style={{ marginTop: 26, display: "inline-block", background: style.accent, color: "#fff", padding: "6px 16px", borderRadius: 6, fontFamily: pickFont(beat.highlight_phrase, "hand", language), fontSize: 32, fontWeight: 700 }}>
            ★ {beat.highlight_phrase}
          </div>
        ) : null}
      </div>

      {/* Metallic Whiteboard Bottom Tray with Dry-Erase Markers */}
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 42, background: "linear-gradient(180deg, #cbd5e1 0%, #94a3b8 100%)", borderTop: "4px solid #64748b", display: "flex", alignItems: "center", gap: 28, paddingLeft: 120 }}>
        <div style={{ width: 110, height: 16, borderRadius: 8, background: "#1e293b" }} />
        <div style={{ width: 110, height: 16, borderRadius: 8, background: style.accent }} />
        <div style={{ width: 110, height: 16, borderRadius: 8, background: style.accent2 }} />
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 2: KINETIC TYPOGRAPHY & MOTION GRAPHICS (Bold Modern Vector + Slam Type)
// ============================================================================
export const KineticMotionRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const pop = spring({ frame: localFrame, fps, config: { damping: 12, stiffness: 240, mass: 0.6 } });
  const rot = interpolate(localS, [0, durS], [0, 35], clamp);
  const imgSrc = safeImg(beat.photo?.src);

  const words = beat.headline.split(/\s+/).filter(Boolean).slice(0, 6);
  const items = beat.items && beat.items.length > 0 ? beat.items.slice(0, 4) : [
    { label: "INDEX A", value: 40, display: "40%" },
    { label: "INDEX B", value: 94, display: "94%", highlight: true },
  ];
  const maxV = Math.max(1, ...items.map((it) => Number(it.value) || 1));

  return (
    <AbsoluteFill style={{ background: `linear-gradient(135deg, ${style.bg} 0%, ${style.bg2} 100%)`, overflow: "hidden" }}>
      {/* Animated Bold Geometric Motion Shapes */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, opacity: 0.22 }}>
        <g transform={`translate(1660, 210) rotate(${rot.toFixed(1)})`}>
          <rect x={-160} y={-160} width={320} height={320} rx={36} fill="none" stroke={style.accent} strokeWidth={10} />
        </g>
        <g transform={`translate(220, 880) rotate(${(-rot * 1.2).toFixed(1)})`}>
          <circle r={210} fill="none" stroke={style.accent2} strokeWidth={10} strokeDasharray="36 22" />
        </g>
        <rect x={0} y={0} width={1920} height={14} fill={style.accent} />
      </svg>

      {/* Main Split Kinetic Composition */}
      <div style={{ position: "absolute", inset: "88px 112px", display: "flex", flexDirection: "row", gap: 56, alignItems: "center" }}>
        {/* Left: Word-by-word Kinetic Typography Slam */}
        <div style={{ flex: 1.08, display: "flex", flexDirection: "column", gap: 22 }}>
          {beat.badge ? (
            <div style={{ alignSelf: "flex-start", background: style.accent2, color: "#08101c", fontFamily: pickFont(beat.badge, "mono", language), fontWeight: 700, fontSize: 24, padding: "8px 20px", borderRadius: 999 }}>
              {beat.badge}
            </div>
          ) : null}

          <div style={{ display: "flex", flexWrap: "wrap", gap: "12px 18px" }}>
            {words.map((w, wi) => {
              const wp = spring({ frame: Math.max(0, localFrame - wi * 3), fps, config: { damping: 12, stiffness: 260, mass: 0.55 } });
              const isAccent = wi === words.length - 1 || wi === 1;
              return (
                <span
                  key={wi}
                  style={{
                    fontFamily: pickFont(w, "display", language),
                    fontWeight: 700,
                    fontSize: hasSinhala(w) ? 68 : 96,
                    lineHeight: 1.0,
                    color: isAccent ? "#fff" : style.text,
                    background: isAccent ? style.accent : "transparent",
                    padding: isAccent ? "4px 18px" : "4px 0",
                    borderRadius: 10,
                    textTransform: hasSinhala(w) ? "none" : "uppercase",
                    transform: `translateY(${((1 - wp) * 52).toFixed(1)}px) scale(${(0.85 + 0.15 * wp).toFixed(3)})`,
                    opacity: wp,
                  }}
                >
                  {w}
                </span>
              );
            })}
          </div>

          <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 32, lineHeight: 1.4, color: style.muted, opacity: pop, marginTop: 10 }}>
            {beat.subtext}
          </div>
        </div>

        {/* Right: Clean Modern Data Card / Shape-Masked Photo */}
        <div style={{ flex: 0.92, height: 780, background: style.surface, borderRadius: 28, border: `3px solid rgba(${style.accentRgb},0.55)`, boxShadow: "0 36px 90px rgba(0,0,0,0.65)", padding: 42, boxSizing: "border-box", display: "flex", flexDirection: "column", justifyContent: "center", opacity: pop, transform: `scale(${(0.92 + 0.08 * pop).toFixed(3)})` }}>
          {beat.role === "stat_shock" ? (
            <div style={{ textAlign: "center" }}>
              <div style={{ fontFamily: pickFont(beat.metric_unit || "", "display", language), fontSize: 152, fontWeight: 700, color: style.accent2, lineHeight: 1.0 }}>
                <RollNum from={beat.metric_from ?? 0} to={beat.metric_to ?? 100} localS={localS} dur={Math.min(1.0, durS * 0.55)} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
              </div>
              <div style={{ fontFamily: pickFont(beat.metric_unit || "", "mono", language), fontSize: 34, fontWeight: 700, color: style.text, marginTop: 18 }}>
                {beat.metric_unit || "VERIFIED"}
              </div>
            </div>
          ) : beat.role === "comparison" || beat.role === "concept_diagram" ? (
            <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
              {items.map((it, idx) => {
                const bp = interpolate(localS, [0.12 + idx * 0.14, 0.72 + idx * 0.14], [0, 1], { ...clamp, easing: easeOut });
                const pct = Math.max(8, (Number(it.value) / maxV) * 100) * bp;
                return (
                  <div key={idx}>
                    <div style={{ display: "flex", justifyContent: "space-between", fontFamily: pickFont(it.label, "mono", language), fontSize: 26, fontWeight: 700, color: style.text, marginBottom: 10 }}>
                      <span>{it.label}</span>
                      <span style={{ color: it.highlight ? style.accent : style.accent2 }}>{it.display || String(it.value)}</span>
                    </div>
                    <div style={{ height: 34, borderRadius: 12, background: "rgba(255,255,255,0.1)", overflow: "hidden" }}>
                      <div style={{ height: "100%", width: `${pct.toFixed(1)}%`, borderRadius: 12, background: it.highlight ? style.accent : style.accent2 }} />
                    </div>
                  </div>
                );
              })}
            </div>
          ) : imgSrc ? (
            <div style={{ width: "100%", height: "100%", borderRadius: 18, overflow: "hidden", position: "relative" }}>
              <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${interpolate(localS, [0, durS], [1.0, 1.1], clamp).toFixed(4)})` }} />
            </div>
          ) : (
            <div style={{ fontFamily: pickFont(beat.caption, "display", language), fontSize: 56, fontWeight: 700, color: style.accent, textAlign: "center" }}>
              {beat.highlight_phrase || beat.caption}
            </div>
          )}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 3: 2D CHARACTER / VECTOR STORYTELLING (Animated Expressive SVG Narrator!)
// ============================================================================
export const VectorCharacterRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const pop = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 190, mass: 0.72 } });

  // Living character animation: blinking, talking mouth, gentle breathing bob, gesturing arm!
  const bob = Math.sin(localS * 4.5) * 6;
  const armWave = Math.sin(localS * 6.0) * 14;
  const blink = (localFrame % 54) < 3 ? 0.12 : 1.0;
  const mouthOpen = 4 + Math.abs(Math.sin(localS * 14.5)) * 16;
  const cloudDrift = interpolate(localS, [0, durS], [0, 75], clamp);
  const mood = beat.character_mood || "explaining";
  const imgSrc = safeImg(beat.photo?.src);

  return (
    <AbsoluteFill style={{ background: `linear-gradient(180deg, ${style.bg} 0%, ${style.bg2} 68%, #2a3342 68%, #1e2530 100%)`, overflow: "hidden" }}>
      {/* Illustrated Vector Sky, Sun & Drifting Clouds */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0 }}>
        <circle cx={1620} cy={170} r={88} fill={style.accent2} opacity={0.85} />
        <g transform={`translate(${(140 + cloudDrift).toFixed(1)}, 120)`} opacity={0.85}>
          <ellipse cx={80} cy={40} rx={75} ry={34} fill="#ffffff" />
          <ellipse cx={140} cy={30} rx={65} ry={38} fill="#ffffff" />
          <ellipse cx={200} cy={44} rx={55} ry={28} fill="#ffffff" />
        </g>
        <g transform={`translate(${(980 - cloudDrift * 0.6).toFixed(1)}, 165)`} opacity={0.7}>
          <ellipse cx={60} cy={30} rx={60} ry={26} fill="#ffffff" />
          <ellipse cx={115} cy={24} rx={52} ry={30} fill="#ffffff" />
        </g>
        {/* Distant stylized hills */}
        <path d="M 0 735 Q 420 560 880 735 T 1920 735 L 1920 755 L 0 755 Z" fill="#3b526b" opacity={0.55} />
      </svg>

      {/* LEFT SIDE: Animated Expressive 2D Vector Storyteller Character */}
      <svg
        width={620}
        height={860}
        viewBox="0 0 620 860"
        style={{
          position: "absolute",
          left: 70,
          bottom: 20,
          transform: `translateY(${((1 - pop) * 140 + bob).toFixed(1)}px)`,
          opacity: pop,
        }}
      >
        {/* Torso & Jacket */}
        <path d="M 165 560 C 165 470 435 470 435 560 L 465 840 L 135 840 Z" fill={style.accent} stroke="#1a1d24" strokeWidth={8} />
        {/* Shirt V-neck */}
        <polygon points="255,485 345,485 300,595" fill="#ffffff" stroke="#1a1d24" strokeWidth={6} />
        {/* Gesturing Right Arm pointing toward Story Board */}
        <g transform={`translate(415, 565) rotate(${(-24 + armWave).toFixed(1)})`}>
          <rect x={0} y={-24} width={150} height={48} rx={24} fill={style.accent} stroke="#1a1d24" strokeWidth={7} />
          <circle cx={155} cy={0} r={26} fill="#f3c49d" stroke="#1a1d24" strokeWidth={6} />
        </g>
        {/* Neck */}
        <rect x={268} y={425} width={64} height={74} rx={20} fill="#e8b48a" stroke="#1a1d24" strokeWidth={7} />
        {/* Head */}
        <ellipse cx={300} cy={315} rx={124} ry={138} fill="#f3c49d" stroke="#1a1d24" strokeWidth={8} />
        {/* Ears */}
        <circle cx={174} cy={325} r={24} fill="#f3c49d" stroke="#1a1d24" strokeWidth={7} />
        <circle cx={426} cy={325} r={24} fill="#f3c49d" stroke="#1a1d24" strokeWidth={7} />
        {/* Stylish Vector Hair */}
        <path d="M 174 295 C 168 155 432 145 426 295 C 402 225 352 212 300 222 C 248 212 198 228 174 295 Z" fill="#1e2430" stroke="#1a1d24" strokeWidth={7} />
        {/* Eyebrows (change angle with mood!) */}
        <line x1={222} y1={mood === "shocked" ? 256 : 272} x2={274} y2={mood === "curious" ? 262 : 272} stroke="#1e2430" strokeWidth={9} strokeLinecap="round" />
        <line x1={326} y1={272} x2={378} y2={mood === "shocked" ? 256 : 268} stroke="#1e2430" strokeWidth={9} strokeLinecap="round" />
        {/* Blinking Expressive Eyes */}
        <g transform={`translate(250, 310) scale(1, ${blink})`}>
          <ellipse rx={16} ry={20} fill="#1e2430" />
          <circle cx={5} cy={-6} r={5} fill="#ffffff" />
        </g>
        <g transform={`translate(350, 310) scale(1, ${blink})`}>
          <ellipse rx={16} ry={20} fill="#1e2430" />
          <circle cx={5} cy={-6} r={5} fill="#ffffff" />
        </g>
        {/* Glasses for intellectual storyteller flair */}
        <rect x={210} y={282} width={80} height={58} rx={14} fill="rgba(255,255,255,0.16)" stroke="#1e2430" strokeWidth={6} />
        <rect x={310} y={282} width={80} height={58} rx={14} fill="rgba(255,255,255,0.16)" stroke="#1e2430" strokeWidth={6} />
        <line x1={290} y1={310} x2={310} y2={310} stroke="#1e2430" strokeWidth={6} />
        {/* Animated Talking Mouth */}
        {mood === "shocked" ? (
          <ellipse cx={300} cy={388} rx={22} ry={22 + mouthOpen * 0.4} fill="#8b1e24" stroke="#1a1d24" strokeWidth={6} />
        ) : (
          <ellipse cx={300} cy={386} rx={30} ry={mouthOpen} fill="#8b1e24" stroke="#1a1d24" strokeWidth={6} />
        )}
      </svg>

      {/* RIGHT SIDE: Illustrated Speech-Bubble Story Card */}
      <div
        style={{
          position: "absolute",
          left: 720,
          right: 96,
          top: 90,
          bottom: 120,
          background: "#ffffff",
          border: "8px solid #1a1d24",
          borderRadius: 36,
          boxShadow: `16px 16px 0px rgba(26,29,36,0.35)`,
          padding: "42px 48px",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 22,
          opacity: pop,
          transform: `scale(${(0.92 + 0.08 * pop).toFixed(3)})`,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ background: style.accent2, color: "#1a1d24", fontFamily: pickFont(beat.badge || "STORY", "display", language), fontWeight: 700, fontSize: 26, padding: "6px 20px", borderRadius: 12, border: "4px solid #1a1d24" }}>
            {beat.badge || "STORY BEAT"}
          </div>
          {beat.metric_to !== undefined ? (
            <div style={{ fontFamily: pickFont(beat.metric_unit || "", "display", language), fontSize: 48, fontWeight: 700, color: style.accent }}>
              <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.8} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} /> {beat.metric_unit || ""}
            </div>
          ) : null}
        </div>

        <div style={{ fontFamily: pickFont(beat.headline, "display", language), fontSize: hasSinhala(beat.headline) ? 54 : 68, fontWeight: 700, color: "#1a1d24", lineHeight: 1.08 }}>
          {beat.headline}
        </div>

        {imgSrc ? (
          <div style={{ flex: 1, borderRadius: 20, border: "5px solid #1a1d24", overflow: "hidden", position: "relative" }}>
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${interpolate(localS, [0, durS], [1.0, 1.08], clamp).toFixed(4)})` }} />
          </div>
        ) : (
          <div style={{ flex: 1, borderRadius: 20, background: "#f8fafc", border: "4px dashed #94a3b8", display: "flex", alignItems: "center", justifyContent: "center", padding: 34, fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 38, color: "#1e293b", textAlign: "center", lineHeight: 1.4 }}>
            {beat.subtext}
          </div>
        )}

        <div style={{ fontFamily: pickFont(beat.caption, "serif", language), fontSize: 30, fontWeight: 700, color: "#334155", lineHeight: 1.35 }}>
          “{beat.subtext || beat.caption}”
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 4: STOCK B-ROLL + DOCUMENTARY VOICEOVER (2.39:1 Cinema Letterbox!)
// ============================================================================
export const CinemaDocBrollRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const zoom = interpolate(localS, [0, durS], [1.02, 1.13], clamp);
  const panX = interpolate(localS, [0, durS], [-18, 18], clamp);
  const textP = spring({ frame: localFrame, fps, config: { damping: 16, stiffness: 140, mass: 0.9 } });
  const imgSrc = safeImg(beat.photo?.src);

  return (
    <AbsoluteFill style={{ background: "#050608", overflow: "hidden" }}>
      {/* Full-bleed Cinema B-Roll Photograph with Smooth Ken Burns */}
      {imgSrc ? (
        <AbsoluteFill>
          <Img
            src={imgSrc}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${zoom.toFixed(4)}) translateX(${panX.toFixed(1)}px)`,
              filter: "contrast(1.12) saturate(0.82) brightness(0.76)",
            }}
          />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 45%, ${style.bg2}, #050608)` }} />
      )}

      {/* Subtle Cinema Vignette & Lower-Third Scrim */}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.35) 0%, rgba(0,0,0,0.08) 45%, rgba(0,0,0,0.88) 88%)" }} />

      {/* Subtle Film Grain Overlay */}
      <Img src={staticFile(`v7/grain${localFrame % 4}.png`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "overlay", opacity: 0.16, pointerEvents: "none" }} />

      {/* Documentary Lower-Third Title & Metric */}
      <div style={{ position: "absolute", left: 112, right: 112, bottom: 150, display: "flex", alignItems: "flex-end", justifyContent: "space-between", gap: 48, opacity: textP, transform: `translateY(${((1 - textP) * 28).toFixed(1)}px)` }}>
        <div style={{ maxWidth: 1180, borderLeft: `6px solid ${style.accent}`, paddingLeft: 32 }}>
          {beat.badge ? (
            <div style={{ fontFamily: pickFont(beat.badge, "mono", language), fontSize: 22, fontWeight: 700, color: style.accent, letterSpacing: hasSinhala(beat.badge) ? "0.02em" : "0.18em", marginBottom: 10 }}>
              {beat.badge}
            </div>
          ) : null}
          <div style={{ fontFamily: pickFont(beat.headline, "serif", language), fontSize: hasSinhala(beat.headline) ? 56 : 66, fontWeight: 700, color: "#f8f6f0", lineHeight: 1.12, textShadow: "0 6px 24px rgba(0,0,0,0.85)" }}>
            {beat.headline}
          </div>
          <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 28, color: "rgba(248,246,240,0.82)", marginTop: 12, lineHeight: 1.38 }}>
            {beat.subtext}
          </div>
        </div>

        {beat.metric_to !== undefined ? (
          <div style={{ textAlign: "right", flexShrink: 0, background: "rgba(0,0,0,0.58)", border: `2px solid ${style.accent}`, padding: "20px 32px" }}>
            <div style={{ fontFamily: pickFont(beat.metric_unit || "", "display", language), fontSize: 82, fontWeight: 700, color: style.accent, lineHeight: 1.0 }}>
              <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.9} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
            </div>
            <div style={{ fontFamily: pickFont(beat.metric_unit || "", "mono", language), fontSize: 22, color: "#f8f6f0", marginTop: 8 }}>
              {beat.metric_unit || ""}
            </div>
          </div>
        ) : null}
      </div>

      {/* 2.39:1 Anamorphic Cinema Letterbox Bars */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 108, background: "#000000" }} />
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 108, background: "#000000" }} />
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 5: 3D RENDER / STYLIZED CGI LOOP (True CSS-3D Isometric Cubes + Floor!)
// ============================================================================
export const Isometric3DRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 190, mass: 0.72 } });
  const rotY = interpolate(localS, [0, durS], [-28, 22], clamp);
  const floatY = Math.sin(localS * 2.8) * 16;
  const floorShift = (localFrame * 3.5) % 100;
  const imgSrc = safeImg(beat.photo?.src);

  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 65% at 50% 30%, ${style.bg2} 0%, ${style.bg} 78%)`, perspective: 1200, overflow: "hidden" }}>
      {/* Receding 3D Perspective Studio Floor */}
      <div
        style={{
          position: "absolute",
          left: "-40%",
          right: "-40%",
          bottom: "-40%",
          height: "88%",
          transformOrigin: "50% 100%",
          transform: "rotateX(68deg)",
          backgroundImage: `linear-gradient(rgba(${style.accentRgb},0.28) 2px, transparent 2px), linear-gradient(90deg, rgba(${style.accentRgb},0.28) 2px, transparent 2px)`,
          backgroundSize: "100px 100px",
          backgroundPosition: `0px ${floorShift}px`,
          maskImage: "linear-gradient(180deg, transparent 0%, #000 65%)",
          WebkitMaskImage: "linear-gradient(180deg, transparent 0%, #000 65%)",
        }}
      />

      {/* LEFT: True 3D Floating Stylized Holographic Monolith / Isometric Tower */}
      <div style={{ position: "absolute", left: 120, top: 140, width: 760, height: 760, perspective: 1100, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div
          style={{
            width: 540,
            height: 540,
            position: "relative",
            transformStyle: "preserve-3d",
            transform: `translateY(${floatY.toFixed(1)}px) rotateX(-14deg) rotateY(${rotY.toFixed(1)}deg) scale(${(0.85 + 0.15 * pop).toFixed(3)})`,
          }}
        >
          {/* Front 3D Face */}
          <div style={{ position: "absolute", inset: 0, transform: "translateZ(120px)", background: style.surface, border: `3px solid ${style.accent}`, boxShadow: `0 0 60px rgba(${style.accentRgb},0.45)`, overflow: "hidden", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            {imgSrc ? (
              <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.18) brightness(0.86)" }} />
            ) : (
              <div style={{ fontFamily: pickFont(beat.metric_unit || "3D", "display", language), fontSize: 124, fontWeight: 700, color: style.accent }}>
                <RollNum from={beat.metric_from ?? 0} to={beat.metric_to ?? 360} localS={localS} dur={0.9} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
              </div>
            )}
          </div>
          {/* Right 3D Extruded Depth Side */}
          <div style={{ position: "absolute", top: 0, right: 0, width: 240, height: 540, transformOrigin: "right center", transform: "translateZ(120px) rotateY(90deg)", background: `linear-gradient(180deg, ${style.accent}, ${style.bg2})`, opacity: 0.72, border: `2px solid ${style.accent2}` }} />
          {/* Top 3D Extruded Lid */}
          <div style={{ position: "absolute", left: 0, top: 0, width: 540, height: 240, transformOrigin: "top center", transform: "translateZ(120px) rotateX(-90deg)", background: `linear-gradient(90deg, ${style.accent2}, ${style.accent})`, opacity: 0.65 }} />
        </div>
      </div>

      {/* RIGHT: Floating 3D Glass Telemetry Panel */}
      <div
        style={{
          position: "absolute",
          left: 960,
          right: 110,
          top: 190,
          background: "rgba(10, 18, 34, 0.84)",
          border: `2px solid rgba(${style.accentRgb},0.65)`,
          borderLeft: `10px solid ${style.accent2}`,
          boxShadow: `0 36px 90px rgba(0,0,0,0.85), 0 0 40px rgba(${style.accentRgb},0.22)`,
          padding: "48px 56px",
          transform: `rotateY(-10deg) translateY(${((1 - pop) * 54).toFixed(1)}px)`,
          opacity: pop,
        }}
      >
        <div style={{ fontFamily: pickFont(beat.badge || "3D MODEL", "mono", language), fontSize: 22, fontWeight: 700, color: style.accent2, letterSpacing: hasSinhala(beat.badge) ? "0.02em" : "0.18em", marginBottom: 16 }}>
          {beat.badge || "3D ARCHITECTURAL VIEW"}
        </div>
        <div style={{ fontFamily: pickFont(beat.headline, "display", language), fontSize: hasSinhala(beat.headline) ? 62 : 78, fontWeight: 700, color: "#ffffff", lineHeight: 1.06 }}>
          {beat.headline}
        </div>
        <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 30, color: style.muted, lineHeight: 1.45, marginTop: 22 }}>
          {beat.subtext}
        </div>
        {beat.metric_to !== undefined ? (
          <div style={{ marginTop: 32, paddingTop: 24, borderTop: "1px solid rgba(255,255,255,0.16)", display: "flex", alignItems: "baseline", gap: 18 }}>
            <span style={{ fontFamily: pickFont(beat.metric_unit || "", "display", language), fontSize: 82, fontWeight: 700, color: style.accent }}>
              <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.9} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
            </span>
            <span style={{ fontFamily: pickFont(beat.metric_unit || "", "mono", language), fontSize: 28, color: "#fff" }}>{beat.metric_unit || ""}</span>
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 6: DARK AESTHETIC / MOOD EDIT (Animated Rain + Night Bokeh + Minimal Serif)
// ============================================================================
export const DarkMoodEditRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, localS, durS } = useBeatClock(beat);
  const fadeIn = interpolate(localS, [0, 0.55], [0, 1], { ...clamp, easing: easeOut });
  const slowZoom = interpolate(localS, [0, durS], [1.0, 1.11], clamp);
  const imgSrc = safeImg(beat.photo?.src);

  // Deterministic falling rain streaks
  const drops = Array.from({ length: 34 }, (_, i) => {
    const x = ((i * 197) % 1920);
    const speed = 32 + (i % 5) * 9;
    const y = ((i * 131 + localFrame * speed) % 1280) - 140;
    const len = 48 + (i % 4) * 18;
    return { x, y, len, op: 0.12 + (i % 3) * 0.08 };
  });

  return (
    <AbsoluteFill style={{ background: "#050608", overflow: "hidden" }}>
      {/* Moody low-key desaturated photo */}
      {imgSrc ? (
        <AbsoluteFill>
          <Img
            src={imgSrc}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${slowZoom.toFixed(4)})`,
              filter: "grayscale(0.78) contrast(1.24) brightness(0.36)",
            }}
          />
        </AbsoluteFill>
      ) : null}

      {/* Deep nocturnal vignette & misty crimson/amber glow */}
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 68% 60% at 50% 48%, rgba(${style.accentRgb},0.16) 0%, rgba(4,5,8,0.92) 85%)` }} />

      {/* Animated falling rain + floating bokeh orbs */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {drops.map((d, idx) => (
          <line key={idx} x1={d.x} y1={d.y} x2={d.x - 12} y2={d.y + d.len} stroke="rgba(210,225,245,0.65)" strokeWidth={1.6} opacity={d.op} />
        ))}
        {[0, 1, 2, 3, 4].map((bi) => {
          const bx = 260 + bi * 360 + Math.sin(localS * 0.8 + bi) * 40;
          const by = 220 + ((bi * 170) % 620) + Math.cos(localS * 0.7 + bi) * 30;
          return <circle key={bi} cx={bx} cy={by} r={34 + bi * 12} fill={`rgba(${style.accentRgb},0.12)`} />;
        })}
      </svg>

      {/* Minimal Centered Moody Serif Caption */}
      <AbsoluteFill style={{ display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "110px 200px", textAlign: "center", opacity: fadeIn }}>
        {beat.badge ? (
          <div style={{ fontFamily: pickFont(beat.badge, "mono", language), fontSize: 21, letterSpacing: hasSinhala(beat.badge) ? "0.02em" : "0.28em", color: style.accent, marginBottom: 26, textTransform: "uppercase" }}>
            {beat.badge}
          </div>
        ) : null}
        <div style={{ fontFamily: pickFont(beat.headline, "serif", language), fontSize: hasSinhala(beat.headline) ? 62 : 78, fontWeight: 700, color: "#f3f4f6", lineHeight: 1.18, textShadow: `0 0 38px rgba(${style.accentRgb},0.45), 0 8px 26px rgba(0,0,0,0.9)` }}>
          {beat.headline}
        </div>
        <div style={{ width: 110, height: 2, background: style.accent, margin: "32px 0" }} />
        <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 34, color: "rgba(229,231,235,0.78)", lineHeight: 1.5, maxWidth: 1180 }}>
          {beat.subtext}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
