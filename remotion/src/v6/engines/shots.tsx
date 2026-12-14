// UNDERCURRENT V6 — 15 Fast-Cut 2D & 3D Documentary Shots
// Adapts structurally (NOT just color!) to each channel's EngineId:
//   - CINE_CUT:     Full-bleed MagnatesMedia drama, Z-depth layered type, red/green tape, rapid kinetic slams
//   - STAGE_3D:     True 3D CSS-perspective floating monoliths (rotateY/rotateX/translateZ), volumetric floor reflections
//   - VOX_PAPER:    Clean light/tactical 50/50 split wipes, crisp vector charts, marker sweeps, grid callouts
//   - DOSSIER_DESK: Tactile archival prints, push-pins, hand-drawn red circles, typewriter redaction tape
//   - VECTOR_STORY: Museum/editorial 2D parallax schematics, layered geometric frames, full Sinhala support
// STRICT RULE: ZERO hooks after any early return!

import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile } from "remotion";
import { ChannelDNA, MapData, V6Shot } from "../types";
import { RollNum, TapeStrip, clamp, easeOut, fontFor, hasSinhala, safeImg, useShotClock } from "../core";

interface ShotProps {
  shot: V6Shot;
  dna: ChannelDNA;
  mapData: MapData;
}

const textCase = (txt: string, dna: ChannelDNA): "uppercase" | "none" =>
  hasSinhala(txt) || !dna.typography.upper ? "none" : "uppercase";

// ============================================================================
// 1. impact_hook (Full-bleed dramatic photo / 3D monolith + kinetic slam words)
// ============================================================================
export const ImpactHookShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 12, stiffness: 220, mass: 0.65 } });
  const subP = interpolate(localS, [0.28, 0.62], [0, 1], { ...clamp, easing: easeOut });
  const bgZoom = interpolate(localS, [0, durS], [1.02, 1.14], clamp);
  const rot3D = dna.engine === "STAGE_3D" ? interpolate(localS, [0, durS], [-9, 7], clamp) : 0;

  const imgSrc = safeImg(shot.photo?.src);
  const badge = String(shot.data.badge || "");
  const h1 = String(shot.data.headline_top || "THE HIDDEN TRUTH");
  const h2 = String(shot.data.headline_accent || "NOBODY SAW COMING");

  if (dna.engine === "VOX_PAPER") {
    // Crisp editorial 50/50 split opener — completely different from dark full-bleed!
    return (
      <AbsoluteFill style={{ padding: "88px 110px", boxSizing: "border-box", display: "flex", flexDirection: "row", gap: 56, alignItems: "center" }}>
        <div style={{ flex: 1.05, display: "flex", flexDirection: "column", gap: 22 }}>
          {badge ? (
            <div style={{ alignSelf: "flex-start", background: dna.palette.accent, color: "#fff", fontFamily: fontFor(badge, "mono", dna), fontWeight: 700, fontSize: 22, padding: "7px 18px", letterSpacing: hasSinhala(badge) ? "0.02em" : "0.14em", opacity: pop }}>
              {badge}
            </div>
          ) : null}
          <div style={{ fontFamily: fontFor(h1, "display", dna), fontWeight: 700, fontSize: hasSinhala(h1) ? 68 : 88, lineHeight: 1.04, color: dna.palette.text, textTransform: textCase(h1, dna), transform: `translateY(${((1 - pop) * 44).toFixed(1)}px)`, opacity: pop }}>
            {h1}
          </div>
          <div style={{ width: `${(subP * 220).toFixed(0)}px`, height: 8, background: dna.palette.accent }} />
          <div style={{ fontFamily: fontFor(h2, "display", dna), fontWeight: 700, fontSize: hasSinhala(h2) ? 54 : 66, lineHeight: 1.08, color: dna.palette.accent, textTransform: textCase(h2, dna), opacity: subP }}>
            {h2}
          </div>
        </div>
        <div style={{ flex: 0.95, height: 780, position: "relative", overflow: "hidden", border: `4px solid ${dna.palette.text}`, boxShadow: `18px 18px 0px ${dna.palette.accent}`, opacity: pop, transform: `scale(${(0.92 + 0.08 * pop).toFixed(3)})` }}>
          {imgSrc ? (
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${bgZoom.toFixed(4)})` }} />
          ) : (
            <div style={{ width: "100%", height: "100%", background: dna.palette.surface }} />
          )}
        </div>
      </AbsoluteFill>
    );
  }

  if (dna.engine === "STAGE_3D") {
    // Floating 3D monolith over perspective grid floor!
    return (
      <AbsoluteFill style={{ perspective: 1300, display: "flex", alignItems: "center", justifyContent: "center" }}>
        <div
          style={{
            width: 1220,
            height: 690,
            position: "relative",
            transformStyle: "preserve-3d",
            transform: `rotateY(${rot3D.toFixed(2)}deg) rotateX(4deg) translateZ(${((pop - 1) * 280).toFixed(0)}px)`,
            boxShadow: `0 48px 110px rgba(0,0,0,0.9), 0 0 0 2px rgba(${dna.palette.accentRgb},0.55)`,
            overflow: "hidden",
            opacity: pop,
          }}
        >
          {imgSrc ? (
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${bgZoom.toFixed(4)})`, filter: "contrast(1.22) saturate(0.22) brightness(0.68)" }} />
          ) : null}
          <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.18) 0%, rgba(0,0,0,0.88) 100%)" }} />
          <div style={{ position: "absolute", left: 64, right: 64, bottom: 56, display: "flex", flexDirection: "column", gap: 12 }}>
            {badge ? (
              <div style={{ alignSelf: "flex-start", background: dna.palette.accent, color: "#fff", fontFamily: fontFor(badge, "mono", dna), fontSize: 22, fontWeight: 700, padding: "6px 16px" }}>
                {badge}
              </div>
            ) : null}
            <div style={{ fontFamily: fontFor(h1, "display", dna), fontWeight: 700, fontSize: hasSinhala(h1) ? 66 : 86, lineHeight: 1.04, color: "#ffffff", textTransform: textCase(h1, dna) }}>
              {h1}
            </div>
            <div style={{ fontFamily: fontFor(h2, "display", dna), fontWeight: 700, fontSize: hasSinhala(h2) ? 54 : 68, color: dna.palette.accent, opacity: subP }}>
              {h2}
            </div>
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  // CINE_CUT / DOSSIER_DESK / VECTOR_STORY dramatic full-bleed cinema opener
  return (
    <AbsoluteFill>
      {imgSrc ? (
        <AbsoluteFill style={{ overflow: "hidden" }}>
          <Img
            src={imgSrc}
            style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${bgZoom.toFixed(4)})`, filter: "contrast(1.16) brightness(0.56)" }}
          />
          <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(0,0,0,0.28) 0%, rgba(0,0,0,0.52) 55%, rgba(0,0,0,0.90) 100%)` }} />
        </AbsoluteFill>
      ) : null}
      {dna.surface.tapeAccent ? (
        <>
          <TapeStrip x={210} y={88} w={195} h={42} rot={-12} color={dna.palette.accent} />
          <TapeStrip x={1710} y={96} w={185} h={40} rot={10} color={dna.palette.accent2} />
        </>
      ) : null}
      <div style={{ position: "absolute", left: 120, right: 120, bottom: 130, display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", gap: 14 }}>
        {badge ? (
          <div style={{ background: dna.palette.accent, color: "#fff", fontFamily: fontFor(badge, "mono", dna), fontWeight: 700, fontSize: 24, padding: "7px 22px", letterSpacing: hasSinhala(badge) ? "0.02em" : "0.14em", opacity: pop }}>
            {badge}
          </div>
        ) : null}
        <div style={{ fontFamily: fontFor(h1, "display", dna), fontWeight: 700, fontSize: hasSinhala(h1) ? 74 : 108, lineHeight: 1.02, color: "#ffffff", textTransform: textCase(h1, dna), textShadow: "0 12px 34px rgba(0,0,0,0.88)", transform: `translateY(${((1 - pop) * 52).toFixed(1)}px) scale(${(0.92 + 0.08 * pop).toFixed(3)})`, opacity: pop }}>
          {h1}
        </div>
        <div style={{ fontFamily: fontFor(h2, "display", dna), fontWeight: 700, fontSize: hasSinhala(h2) ? 60 : 84, lineHeight: 1.04, color: dna.palette.accent, textTransform: textCase(h2, dna), textShadow: `0 6px 30px rgba(${dna.palette.accentRgb},0.55), 0 8px 24px rgba(0,0,0,0.9)`, opacity: subP, transform: `translateY(${((1 - subP) * 28).toFixed(1)}px)` }}>
          {h2}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 2. zdepth_cutout (Giant display word BEHIND focal photo/3D tilted card!)
// ============================================================================
export const ZDepthCutoutShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 210, mass: 0.7 } });
  const textP = interpolate(localS, [0.15, 0.55], [0, 1], { ...clamp, easing: easeOut });
  const parallax = interpolate(localS, [0, durS], [-28, 28], clamp);

  const imgSrc = safeImg(shot.photo?.src);
  const giant = String(shot.data.giant_word || shot.data.top_words || "EMPIRE");
  const sub = String(shot.data.bottom_words || shot.data.caption || "");
  const kicker = String(shot.data.kicker || "");

  return (
    <AbsoluteFill style={{ perspective: 1500, overflow: "hidden" }}>
      {/* BACK LAYER: Giant typography behind the focal visual */}
      <div
        style={{
          position: "absolute",
          left: 60,
          right: 60,
          top: 90,
          textAlign: "center",
          fontFamily: fontFor(giant, "display", dna),
          fontWeight: 700,
          fontSize: hasSinhala(giant) ? 130 : 220,
          lineHeight: 0.94,
          color: dna.surface.mode === "light" ? `rgba(${dna.palette.accentRgb},0.22)` : `rgba(255,255,255,0.13)`,
          textTransform: textCase(giant, dna),
          transform: `translateX(${(-parallax * 0.8).toFixed(1)}px) scale(${(0.92 + 0.08 * pop).toFixed(3)})`,
          whiteSpace: "nowrap",
          overflow: "hidden",
        }}
      >
        {giant}
      </div>

      {/* FOREGROUND LAYER: 3D angled photo card + crisp kinetic callout */}
      <div style={{ position: "absolute", inset: "110px 120px", display: "flex", flexDirection: "row", alignItems: "center", gap: 64 }}>
        <div
          style={{
            width: 760,
            height: 760,
            position: "relative",
            flexShrink: 0,
            background: dna.palette.paper,
            padding: dna.engine === "DOSSIER_DESK" ? 28 : 14,
            boxSizing: "border-box",
            boxShadow: `0 38px 90px rgba(0,0,0,0.75), 0 0 0 3px ${dna.palette.accent}`,
            transform: `rotateY(${dna.engine === "STAGE_3D" ? "11deg" : "0deg"}) rotate(${dna.engine === "DOSSIER_DESK" ? "-2.2deg" : "-1deg"}) translateX(${(parallax * 0.45).toFixed(1)}px) scale(${(0.88 + 0.12 * pop).toFixed(3)})`,
            opacity: pop,
          }}
        >
          {imgSrc ? (
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.14)" }} />
          ) : (
            <div style={{ width: "100%", height: "100%", background: dna.palette.surface }} />
          )}
          {dna.surface.tapeAccent ? <TapeStrip x={110} y={10} w={160} h={38} rot={-22} color={dna.palette.accent} /> : null}
        </div>

        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 22 }}>
          {kicker ? (
            <div style={{ alignSelf: "flex-start", background: dna.palette.accent, color: "#fff", fontFamily: fontFor(kicker, "mono", dna), fontWeight: 700, fontSize: 23, padding: "7px 18px", opacity: textP }}>
              {kicker}
            </div>
          ) : null}
          <div style={{ fontFamily: fontFor(giant, "display", dna), fontWeight: 700, fontSize: hasSinhala(giant) ? 66 : 94, lineHeight: 1.03, color: dna.palette.text, textTransform: textCase(giant, dna), opacity: textP, transform: `translateX(${((1 - textP) * 50).toFixed(1)}px)` }}>
            {giant}
          </div>
          {sub ? (
            <div style={{ fontFamily: fontFor(sub, "body", dna), fontSize: 34, lineHeight: 1.38, color: dna.palette.muted, opacity: textP }}>
              {sub}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 3. stat_slam (Giant rolling number + animated gauge bar + stamp)
// ============================================================================
export const StatSlamShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 220, mass: 0.65 } });
  const barP = interpolate(localS, [0.12, Math.min(durS * 0.72, 1.35)], [0, 1], { ...clamp, easing: easeOut });
  const rot3D = dna.engine === "STAGE_3D" ? interpolate(localS, [0, durS], [-7, 6], clamp) : 0;

  const eyebrow = String(shot.data.eyebrow || "KEY FIGURE");
  const fromVal = Number(shot.data.from ?? 0);
  const toVal = Number(shot.data.to ?? 100);
  const prefix = String(shot.data.prefix || "");
  const suffix = String(shot.data.suffix || "");
  const unit = String(shot.data.unit || "");
  const sublabel = String(shot.data.sublabel || "");
  const rollDur = Math.min(durS * 0.55, 1.15);
  const moneyHighlight = prefix.includes("$") || unit.toLowerCase().includes("billion") || unit.toLowerCase().includes("million");
  const numColor = moneyHighlight ? dna.palette.accent2 : dna.palette.accent;

  return (
    <AbsoluteFill style={{ perspective: 1400, display: "flex", alignItems: "center", justifyContent: "center", padding: "90px 128px", boxSizing: "border-box" }}>
      <div
        style={{
          width: "100%",
          maxWidth: 1460,
          background: dna.palette.surface,
          border: `3px solid rgba(${dna.palette.accentRgb},0.48)`,
          borderLeft: `16px solid ${numColor}`,
          boxShadow: dna.surface.mode === "light" ? `20px 20px 0px ${dna.palette.text}` : "0 42px 100px rgba(0,0,0,0.82)",
          padding: "64px 76px",
          boxSizing: "border-box",
          transform: `rotateY(${rot3D.toFixed(2)}deg) translateY(${((1 - pop) * 65).toFixed(1)}px) scale(${(0.92 + 0.08 * pop).toFixed(3)})`,
          opacity: pop,
          position: "relative",
        }}
      >
        <div style={{ fontFamily: fontFor(eyebrow, "mono", dna), fontWeight: 700, fontSize: 26, color: dna.palette.muted, letterSpacing: hasSinhala(eyebrow) ? "0.02em" : "0.14em", marginBottom: 18 }}>
          {eyebrow}
        </div>
        <div style={{ display: "flex", alignItems: "baseline", gap: 28, flexWrap: "wrap", fontFamily: fontFor(unit || prefix, "display", dna), fontWeight: 700, fontSize: 162, lineHeight: 1.0, color: numColor }}>
          <RollNum from={fromVal} to={toVal} localS={localS} dur={rollDur} prefix={prefix} suffix={suffix} />
          {unit ? <span style={{ fontSize: 58, color: dna.palette.text }}>{unit}</span> : null}
        </div>
        <div style={{ marginTop: 40, height: 18, width: "100%", background: dna.surface.mode === "light" ? "rgba(0,0,0,0.12)" : "rgba(255,255,255,0.12)", overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${(barP * 100).toFixed(1)}%`, background: numColor }} />
        </div>
        {sublabel ? (
          <div style={{ marginTop: 28, fontFamily: fontFor(sublabel, "body", dna), fontSize: 32, lineHeight: 1.4, color: dna.palette.text }}>
            {sublabel}
          </div>
        ) : null}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 4. split_compare (Crisp 50/50 Animated Comparison — Left vs Right)
// ============================================================================
export const SplitCompareShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, localFrame } = useShotClock(shot);
  const leftP = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 210, mass: 0.7 } });
  const rightP = spring({ frame: Math.max(0, localFrame - 6), fps, config: { damping: 14, stiffness: 210, mass: 0.7 } });

  const leftTitle = String(shot.data.left_title || "THEN");
  const leftVal = String(shot.data.left_value || "OLD MODEL");
  const leftSub = String(shot.data.left_sub || "");
  const rightTitle = String(shot.data.right_title || "NOW");
  const rightVal = String(shot.data.right_value || "NEW SCALE");
  const rightSub = String(shot.data.right_sub || "");
  const imgA = safeImg(shot.photo?.src);
  const imgB = safeImg(shot.photo2?.src);

  return (
    <AbsoluteFill style={{ display: "flex", flexDirection: "row", padding: "86px 104px", gap: 40, boxSizing: "border-box" }}>
      {/* LEFT PANEL */}
      <div style={{ flex: 1, background: dna.palette.surface, border: `3px solid rgba(255,255,255,0.15)`, position: "relative", overflow: "hidden", display: "flex", flexDirection: "column", justifyContent: "flex-end", padding: 52, transform: `translateX(${((1 - leftP) * -120).toFixed(1)}px)`, opacity: leftP }}>
        {imgA ? <Img src={imgA} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.34 }} /> : null}
        <div style={{ position: "relative", fontFamily: fontFor(leftTitle, "mono", dna), fontWeight: 700, fontSize: 25, color: dna.palette.muted, marginBottom: 14 }}>{leftTitle}</div>
        <div style={{ position: "relative", fontFamily: fontFor(leftVal, "display", dna), fontWeight: 700, fontSize: hasSinhala(leftVal) ? 62 : 84, lineHeight: 1.05, color: dna.palette.text, marginBottom: 16 }}>{leftVal}</div>
        <div style={{ position: "relative", fontFamily: fontFor(leftSub, "body", dna), fontSize: 28, color: dna.palette.muted, lineHeight: 1.4 }}>{leftSub}</div>
      </div>

      {/* VS DIVIDER */}
      <div style={{ alignSelf: "center", width: 82, height: 82, borderRadius: "50%", background: dna.palette.accent, color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: fontFor("VS", "display", dna), fontWeight: 700, fontSize: 34, flexShrink: 0, boxShadow: "0 10px 28px rgba(0,0,0,0.6)", transform: `scale(${rightP.toFixed(3)})` }}>
        VS
      </div>

      {/* RIGHT PANEL (ACCENTED WINNER) */}
      <div style={{ flex: 1, background: dna.palette.surface, border: `4px solid ${dna.palette.accent}`, position: "relative", overflow: "hidden", display: "flex", flexDirection: "column", justifyContent: "flex-end", padding: 52, transform: `translateX(${((1 - rightP) * 120).toFixed(1)}px)`, opacity: rightP, boxShadow: `0 26px 64px rgba(${dna.palette.accentRgb},0.28)` }}>
        {imgB ? <Img src={imgB} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.38 }} /> : null}
        <div style={{ position: "relative", fontFamily: fontFor(rightTitle, "mono", dna), fontWeight: 700, fontSize: 25, color: dna.palette.accent, marginBottom: 14 }}>{rightTitle}</div>
        <div style={{ position: "relative", fontFamily: fontFor(rightVal, "display", dna), fontWeight: 700, fontSize: hasSinhala(rightVal) ? 62 : 84, lineHeight: 1.05, color: dna.palette.accent2, marginBottom: 16 }}>{rightVal}</div>
        <div style={{ position: "relative", fontFamily: fontFor(rightSub, "body", dna), fontSize: 28, color: dna.palette.text, lineHeight: 1.4 }}>{rightSub}</div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 5. doc_highlighter (Archival / Editorial document with TRUE inline highlighter)
// ============================================================================
export const DocHighlighterShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 190, mass: 0.75 } });
  const header = String(shot.data.header || "PRIMARY RECORD");
  const dateLbl = String(shot.data.date_label || "");
  const segments: { text: string; highlight?: boolean }[] = Array.isArray(shot.data.segments)
    ? shot.data.segments
    : [{ text: String(shot.data.quote || "Documented evidence.") }];

  let hCount = 0;
  return (
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", padding: "86px 140px", boxSizing: "border-box" }}>
      <div
        style={{
          width: "100%",
          maxWidth: 1320,
          background: dna.palette.paper,
          color: dna.palette.ink,
          padding: "54px 66px",
          boxSizing: "border-box",
          borderTop: `12px solid ${dna.palette.accent}`,
          boxShadow: "0 36px 86px rgba(0,0,0,0.72)",
          transform: `rotate(${dna.engine === "DOSSIER_DESK" ? "-1.3deg" : "0deg"}) translateY(${((1 - pop) * 70).toFixed(1)}px)`,
          opacity: pop,
          position: "relative",
        }}
      >
        <Img src={staticFile("v6/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.36, mixBlendMode: "multiply", pointerEvents: "none" }} />
        <div style={{ position: "relative", display: "flex", justifyContent: "space-between", borderBottom: "2px solid rgba(25,20,16,0.28)", paddingBottom: 16, marginBottom: 30, fontFamily: fontFor(header, "mono", dna), fontWeight: 700, fontSize: 23, color: dna.palette.accent }}>
          <span>{header}</span>
          <span style={{ color: "rgba(30,24,18,0.68)" }}>{dateLbl}</span>
        </div>
        <div style={{ position: "relative", fontFamily: fontFor(segments.map((s) => s.text).join(" "), "body", dna), fontSize: 38, lineHeight: 1.56, color: dna.palette.ink }}>
          {segments.map((sg, i) => {
            if (!sg.highlight) return <span key={i}>{sg.text}</span>;
            const hs = 0.25 + hCount * Math.min(0.65, durS * 0.25);
            hCount += 1;
            const hp = interpolate(localS, [hs, hs + 0.34], [0, 1], { ...clamp, easing: easeOut });
            return (
              <span
                key={i}
                style={{
                  display: "inline",
                  padding: "2px 10px",
                  margin: "0 2px",
                  borderRadius: 3,
                  color: hp > 0.35 ? "#ffffff" : dna.palette.ink,
                  fontWeight: 700,
                  backgroundImage: `linear-gradient(90deg, ${dna.palette.accent} ${(hp * 100).toFixed(1)}%, transparent ${(hp * 100).toFixed(1)}%)`,
                  boxDecorationBreak: "clone",
                  WebkitBoxDecorationBreak: "clone",
                }}
              >
                {sg.text}
              </span>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 6. bar_chart_live (Animated multi-bar comparison drawing fast!)
// ============================================================================
export const BarChartLiveShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });
  const title = String(shot.data.title || "DATA COMPARISON");
  const bars: { label: string; value: number; display?: string; highlight?: boolean }[] = Array.isArray(shot.data.bars) && shot.data.bars.length > 0
    ? shot.data.bars.slice(0, 5)
    : [
        { label: "BASELINE", value: 30, display: "30" },
        { label: "BREAKOUT", value: 96, display: "96", highlight: true },
      ];
  const maxV = Math.max(1, ...bars.map((b) => Number(b.value) || 1));

  return (
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", padding: "88px 128px", boxSizing: "border-box" }}>
      <div style={{ width: "100%", maxWidth: 1440, background: dna.palette.surface, border: `3px solid rgba(${dna.palette.accentRgb},0.42)`, padding: "52px 64px", boxSizing: "border-box", opacity: pop, transform: `translateY(${((1 - pop) * 52).toFixed(1)}px)` }}>
        <div style={{ fontFamily: fontFor(title, "display", dna), fontWeight: 700, fontSize: 54, color: dna.palette.text, marginBottom: 38, textTransform: textCase(title, dna) }}>
          {title}
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
          {bars.map((b, i) => {
            const bp = interpolate(localS, [0.12 + i * 0.14, 0.72 + i * 0.14], [0, 1], { ...clamp, easing: easeOut });
            const wPct = Math.max(6, (Number(b.value) / maxV) * 100) * bp;
            const col = b.highlight ? dna.palette.accent : dna.palette.accent2;
            return (
              <div key={i}>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 10, fontFamily: fontFor(b.label, "mono", dna), fontSize: 26, fontWeight: 700, color: dna.palette.text }}>
                  <span>{b.label}</span>
                  <span style={{ color: col }}>{b.display ?? String(b.value)}</span>
                </div>
                <div style={{ height: 34, width: "100%", background: dna.surface.mode === "light" ? "rgba(0,0,0,0.10)" : "rgba(255,255,255,0.10)" }}>
                  <div style={{ height: "100%", width: `${wPct.toFixed(1)}%`, background: col }} />
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 7. line_chart_surge (Animated exponential growth / crash curve with glowing dot)
// ============================================================================
export const LineChartSurgeShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });
  const drawP = interpolate(localS, [0.15, Math.min(durS * 0.75, 1.45)], [0, 1], { ...clamp, easing: easeOut });

  const title = String(shot.data.title || "TRAJECTORY");
  const ptsRaw: { label: string; value: number }[] = Array.isArray(shot.data.points) && shot.data.points.length >= 3
    ? shot.data.points.slice(0, 6)
    : [
        { label: "YR 1", value: 12 },
        { label: "YR 2", value: 24 },
        { label: "YR 3", value: 41 },
        { label: "YR 4", value: 88 },
      ];
  const maxV = Math.max(1, ...ptsRaw.map((p) => Number(p.value) || 1));
  const W = 1240;
  const H = 430;
  const coords = ptsRaw.map((p, i) => [
    80 + (i / Math.max(1, ptsRaw.length - 1)) * (W - 160),
    H - 60 - (Number(p.value) / maxV) * (H - 120),
  ]);
  const pathD = "M" + coords.map((c) => `${c[0].toFixed(1)},${c[1].toFixed(1)}`).join(" L");
  const last = coords[coords.length - 1];

  return (
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", padding: "88px 128px", boxSizing: "border-box" }}>
      <div style={{ width: "100%", maxWidth: 1440, background: dna.palette.surface, border: `3px solid rgba(${dna.palette.accentRgb},0.42)`, padding: "48px 64px", boxSizing: "border-box", opacity: pop }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", marginBottom: 26 }}>
          <div style={{ fontFamily: fontFor(title, "display", dna), fontWeight: 700, fontSize: 52, color: dna.palette.text, textTransform: textCase(title, dna) }}>
            {title}
          </div>
          {shot.data.peak_label ? (
            <div style={{ background: dna.palette.accent, color: "#fff", fontFamily: fontFor(String(shot.data.peak_label), "mono", dna), fontWeight: 700, fontSize: 26, padding: "6px 18px" }}>
              {String(shot.data.peak_label)}
            </div>
          ) : null}
        </div>
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ width: "100%", height: "auto" }}>
          {[0, 1, 2, 3].map((row) => {
            const yy = 60 + row * ((H - 120) / 3);
            return <line key={row} x1={60} y1={yy} x2={W - 60} y2={yy} stroke={dna.surface.mode === "light" ? "rgba(0,0,0,0.14)" : "rgba(255,255,255,0.14)"} strokeWidth={1.5} />;
          })}
          <path d={pathD} fill="none" stroke={dna.palette.accent} strokeWidth={8} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - drawP} />
          {coords.map((c, idx) => (
            <g key={idx} opacity={drawP > idx / Math.max(1, coords.length) ? 1 : 0}>
              <circle cx={c[0]} cy={c[1]} r={11} fill={dna.palette.accent2} stroke={dna.palette.bg} strokeWidth={3} />
              <text x={c[0]} y={H - 16} textAnchor="middle" fontFamily={fontFor(ptsRaw[idx].label, "mono", dna)} fontWeight={700} fontSize={22} fill={dna.palette.muted}>
                {ptsRaw[idx].label}
              </text>
            </g>
          ))}
          {drawP > 0.92 ? <circle cx={last[0]} cy={last[1]} r={26} fill={`rgba(${dna.palette.accentRgb},0.32)`} /> : null}
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 8. node_web_3d (Animated 2D/3D Hub & Network Graph)
// ============================================================================
export const NodeWeb3DShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 210, mass: 0.7 } });
  const rotY = dna.engine === "STAGE_3D" ? interpolate(localS, [0, durS], [-12, 10], clamp) : 0;

  const title = String(shot.data.title || "CONNECTED SYSTEM");
  const hub = String(shot.data.center_label || "CORE");
  const nodes: string[] = Array.isArray(shot.data.nodes) && shot.data.nodes.length >= 3
    ? shot.data.nodes.slice(0, 6).map(String)
    : ["NODE 1", "NODE 2", "NODE 3", "NODE 4", "NODE 5", "NODE 6"];

  const cx = 720;
  const cy = 410;
  const R = 265;

  return (
    <AbsoluteFill style={{ perspective: 1400, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", padding: "64px 120px", boxSizing: "border-box" }}>
      <div style={{ fontFamily: fontFor(title, "display", dna), fontWeight: 700, fontSize: 54, color: dna.palette.text, marginBottom: 14, textTransform: textCase(title, dna), opacity: pop }}>
        {title}
      </div>
      <div style={{ width: 1440, height: 800, transform: `rotateY(${rotY.toFixed(2)}deg)` }}>
        <svg width={1440} height={800} viewBox="0 0 1440 800" style={{ width: "100%", height: "100%" }}>
          <circle cx={cx} cy={cy} r={R} fill="none" stroke={`rgba(${dna.palette.accentRgb},0.48)`} strokeWidth={3.5} strokeDasharray="12 10" opacity={pop} />
          {nodes.map((lbl, idx) => {
            const ang = -Math.PI / 2 + (idx / nodes.length) * Math.PI * 2;
            const nx = cx + Math.cos(ang) * R;
            const ny = cy + Math.sin(ang) * R;
            const np = spring({ frame: Math.max(0, localFrame - 3 - idx * 3), fps, config: { damping: 13, stiffness: 220, mass: 0.65 } });
            return (
              <g key={idx} opacity={np}>
                <line x1={cx} y1={cy} x2={cx + (nx - cx) * np} y2={cy + (ny - cy) * np} stroke={dna.palette.accent} strokeWidth={3.5} />
                <circle cx={nx} cy={ny} r={58 * np} fill={dna.palette.surface} stroke={dna.palette.accent} strokeWidth={4} />
                <text x={nx} y={ny + 8} textAnchor="middle" fontFamily={fontFor(lbl, "mono", dna)} fontWeight={700} fontSize={20} fill={dna.palette.text}>
                  {lbl.slice(0, 14)}
                </text>
              </g>
            );
          })}
          <g transform={`translate(${cx},${cy}) scale(${pop})`}>
            <circle r={96} fill={dna.palette.accent} stroke={dna.palette.text} strokeWidth={4} />
            <text x={0} y={9} textAnchor="middle" fontFamily={fontFor(hub, "display", dna)} fontWeight={700} fontSize={28} fill="#ffffff">
              {hub.slice(0, 14)}
            </text>
          </g>
        </svg>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 9. geo_map_flight (Projected Real GeoJSON Map + Glowing Nations + Animated Vehicle)
// ============================================================================
const projXY = (m: MapData, lon: number, lat: number): [number, number] => [
  Math.max(140, Math.min(m.w - 140, (lon - m.proj.lon0) * m.proj.c * m.proj.k)),
  Math.max(140, Math.min(m.h - 140, (m.proj.latTop - lat) * m.proj.k)),
];

export const GeoMapFlightShot: React.FC<ShotProps> = ({ shot, dna, mapData }) => {
  const { localS, durS } = useShotClock(shot);
  const routeP = interpolate(localS, [0.18, Math.max(0.5, durS * 0.82)], [0, 1], { ...clamp, easing: easeOut });
  const zoom = interpolate(localS, [0, durS], [1.0, 1.09], clamp);

  const orig = shot.data.origin || { name: "ORIGIN", lon: 2.35, lat: 48.86 };
  const dest = shot.data.dest || { name: "DESTINATION", lon: 16.37, lat: 48.21 };
  const pA = projXY(mapData, Number(orig.lon), Number(orig.lat));
  const pB = projXY(mapData, Number(dest.lon), Number(dest.lat));
  const pC: [number, number] = [(pA[0] + pB[0]) / 2, Math.min(pA[1], pB[1]) - 220];

  const q = (u: number): [number, number] => [
    (1 - u) ** 2 * pA[0] + 2 * (1 - u) * u * pC[0] + u * u * pB[0],
    (1 - u) ** 2 * pA[1] + 2 * (1 - u) * u * pC[1] + u * u * pB[1],
  ];
  const tip = q(routeP);
  const prev = q(Math.max(0, routeP - 0.02));
  const ang = (Math.atan2(tip[1] - prev[1], tip[0] - prev[0]) * 180) / Math.PI;
  const focusKeys: string[] = Array.isArray(shot.data.focus_keys) ? shot.data.focus_keys : [];
  const label = String(shot.data.route_label || `${orig.name} -> ${dest.name}`);

  return (
    <AbsoluteFill style={{ padding: "70px 96px", boxSizing: "border-box" }}>
      <div style={{ width: "100%", height: "100%", position: "relative", overflow: "hidden", border: `4px solid ${dna.palette.accent}`, boxShadow: "0 36px 86px rgba(0,0,0,0.72)", background: dna.surface.mode === "light" ? "#e4dcc8" : "#0b1620" }}>
        <svg viewBox={`0 0 ${mapData.w} ${mapData.h}`} style={{ width: "100%", height: "100%", transform: `scale(${zoom.toFixed(4)})` }}>
          {Object.entries(mapData.shapes || {}).map(([name, d]) => {
            const isFocus = focusKeys.includes(name);
            return (
              <path
                key={name}
                d={d}
                fillRule="evenodd"
                fill={isFocus ? `rgba(${dna.palette.accentRgb},0.48)` : dna.surface.mode === "light" ? "rgba(182,166,132,0.58)" : "rgba(105,148,175,0.38)"}
                stroke={isFocus ? dna.palette.accent : dna.surface.mode === "light" ? "rgba(45,34,22,0.75)" : "rgba(180,220,245,0.45)"}
                strokeWidth={isFocus ? 7 : 2.5}
              />
            );
          })}
          <path d={`M${pA[0]},${pA[1]} Q${pC[0]},${pC[1]} ${pB[0]},${pB[1]}`} fill="none" stroke={dna.palette.accent} strokeWidth={18} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - routeP} />
          <polygon points="44,0 -26,-28 -26,28" fill={dna.palette.accent2} transform={`translate(${tip[0]},${tip[1]}) rotate(${ang})`} />
          <circle cx={pA[0]} cy={pA[1]} r={24} fill={dna.palette.accent} stroke="#fff" strokeWidth={6} />
          <circle cx={pB[0]} cy={pB[1]} r={24} fill={dna.palette.accent2} stroke="#fff" strokeWidth={6} />
          <text x={pA[0]} y={pA[1] - 46} textAnchor="middle" fontFamily={fontFor(String(orig.name), "mono", dna)} fontWeight={700} fontSize={72} fill={dna.surface.mode === "light" ? "#14100c" : "#ffffff"}>
            {String(orig.name).toUpperCase()}
          </text>
          <text x={pB[0]} y={pB[1] - 46} textAnchor="middle" fontFamily={fontFor(String(dest.name), "mono", dna)} fontWeight={700} fontSize={72} fill={dna.palette.accent}>
            {String(dest.name).toUpperCase()}
          </text>
        </svg>
        <div style={{ position: "absolute", left: 32, bottom: 28, background: dna.palette.bg, borderLeft: `8px solid ${dna.palette.accent}`, color: dna.palette.text, fontFamily: fontFor(label, "mono", dna), fontWeight: 700, fontSize: 28, padding: "12px 24px" }}>
          {label}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 10. blueprint_draw (Animated 2D Vector Schematic + Real Reference Photo)
// ============================================================================
export const BlueprintDrawShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const draw1 = interpolate(localS, [0.08, Math.min(1.0, durS * 0.55)], [0, 1], { ...clamp, easing: easeOut });
  const draw2 = interpolate(localS, [0.35, Math.min(1.4, durS * 0.85)], [0, 1], { ...clamp, easing: easeOut });
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });

  const kind = String(shot.data.schematic_type || "gears").toLowerCase();
  const title = String(shot.data.label || "STRUCTURAL MECHANISM");
  const spec = String(shot.data.stat_text || "TECHNICAL SPEC");
  const imgSrc = safeImg(shot.photo?.src);

  return (
    <AbsoluteFill style={{ padding: "86px 110px", boxSizing: "border-box", display: "flex", flexDirection: "row", gap: 48, alignItems: "center" }}>
      <div style={{ flex: 1, height: 790, background: "#0c141d", border: `3px solid ${dna.palette.accent}`, position: "relative", padding: 38, boxSizing: "border-box", boxShadow: "0 30px 76px rgba(0,0,0,0.75)", opacity: pop }}>
        <div style={{ position: "absolute", inset: 0, backgroundImage: "linear-gradient(rgba(180,225,255,0.08) 1px, transparent 1px), linear-gradient(90deg, rgba(180,225,255,0.08) 1px, transparent 1px)", backgroundSize: "36px 36px" }} />
        <div style={{ position: "relative", fontFamily: fontFor(spec, "mono", dna), fontWeight: 700, fontSize: 22, color: dna.palette.accent2, marginBottom: 12 }}>{spec}</div>
        <svg width={640} height={590} viewBox="0 0 600 560" style={{ position: "relative", width: "100%", height: 590 }}>
          {kind === "tower" ? (
            <>
              <line x1={70} y1={500} x2={70 + 460 * draw1} y2={500} stroke="#eef6ff" strokeWidth={3.5} />
              <path d="M150,500 Q235,375 278,185 L292,65 L300,40 L308,65 L322,185 Q365,375 450,500" fill="none" stroke="#eef6ff" strokeWidth={5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw1} />
              <path d="M210,500 A90,80 0 0,1 390,500" fill="none" stroke={dna.palette.accent} strokeWidth={4.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
            </>
          ) : kind === "circuit" ? (
            <>
              <rect x={170} y={150} width={260} height={260} rx={16} fill="none" stroke="#eef6ff" strokeWidth={5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw1} />
              <rect x={230} y={210} width={140} height={140} fill="none" stroke={dna.palette.accent} strokeWidth={5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
            </>
          ) : (
            <>
              <circle cx={230} cy={300} r={118} fill="none" stroke="#eef6ff" strokeWidth={5} strokeDasharray="20 10" opacity={draw1} />
              <circle cx={230} cy={300} r={46} fill="none" stroke={dna.palette.accent} strokeWidth={5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
              <circle cx={408} cy={210} r={82} fill="none" stroke={dna.palette.accent2} strokeWidth={5} strokeDasharray="16 8" opacity={draw2} />
            </>
          )}
        </svg>
        <div style={{ position: "absolute", left: 38, bottom: 26, background: dna.palette.accent, color: "#fff", fontFamily: fontFor(title, "mono", dna), fontWeight: 700, fontSize: 25, padding: "8px 20px" }}>
          {title}
        </div>
      </div>

      {imgSrc ? (
        <div style={{ width: 680, height: 790, position: "relative", overflow: "hidden", border: `4px solid ${dna.palette.paper}`, boxShadow: "0 30px 76px rgba(0,0,0,0.7)", opacity: pop }}>
          <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          {shot.photo?.caption ? (
            <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, background: "rgba(0,0,0,0.78)", color: "#fff", fontFamily: fontFor(shot.photo.caption, "mono", dna), fontSize: 22, padding: "14px 22px" }}>
              {shot.photo.caption}
            </div>
          ) : null}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ============================================================================
// 11. newspaper_flash (Breaking Press Front-Page Drop + Animated Red Circle)
// ============================================================================
export const NewspaperFlashShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 210, mass: 0.7 } });
  const hlP = interpolate(localS, [0.35, 0.8], [0, 1], { ...clamp, easing: easeOut });
  const masthead = String(shot.data.masthead || "THE DAILY CHRONICLE");
  const headline = String(shot.data.headline || "EXTRAORDINARY DISCOVERY SHAKES MARKETS");
  const subhead = String(shot.data.subhead || "Archived press report");
  const imgSrc = safeImg(shot.photo?.src);

  return (
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", padding: "70px 140px", boxSizing: "border-box" }}>
      <div style={{ width: "100%", maxWidth: 1360, height: 860, background: dna.palette.paper, color: dna.palette.ink, padding: "44px 58px", boxSizing: "border-box", boxShadow: "0 38px 90px rgba(0,0,0,0.78)", transform: `rotate(${(-1.6 + (1 - pop) * 8).toFixed(2)}deg) scale(${(0.9 + 0.1 * pop).toFixed(3)})`, opacity: pop, position: "relative" }}>
        <Img src={staticFile("v6/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.44, mixBlendMode: "multiply", pointerEvents: "none" }} />
        <div style={{ position: "relative", textAlign: "center", borderTop: `4px solid ${dna.palette.ink}`, borderBottom: `4px double ${dna.palette.ink}`, padding: "12px 0", fontFamily: fontFor(masthead, "body", dna), fontWeight: 700, fontSize: 30, letterSpacing: "0.14em" }}>
          {masthead}
        </div>
        <div style={{ position: "relative", marginTop: 26, fontFamily: fontFor(headline, "display", dna), fontWeight: 700, fontSize: hasSinhala(headline) ? 58 : 78, lineHeight: 1.05, textAlign: "center", textTransform: textCase(headline, dna) }}>
          <span style={{ backgroundImage: `linear-gradient(90deg, rgba(${dna.palette.accentRgb},0.28) ${(hlP * 100).toFixed(1)}%, transparent ${(hlP * 100).toFixed(1)}%)`, padding: "0 10px" }}>
            {headline}
          </span>
        </div>
        <div style={{ position: "relative", marginTop: 32, display: "flex", gap: 36, height: 470 }}>
          {imgSrc ? (
            <div style={{ flex: 1.1, overflow: "hidden", border: `2px solid ${dna.palette.ink}` }}>
              <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(0.7) contrast(1.18)" }} />
            </div>
          ) : null}
          <div style={{ flex: 0.9, display: "flex", flexDirection: "column", justifyContent: "center", gap: 18 }}>
            <div style={{ fontFamily: fontFor(subhead, "body", dna), fontSize: 32, lineHeight: 1.45, color: dna.palette.ink }}>
              {subhead}
            </div>
            <div style={{ height: 4, width: `${(hlP * 100).toFixed(0)}%`, background: dna.palette.accent }} />
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 12. quote_spotlight (Editorial Quote Card with Spotlight Accent Bar)
// ============================================================================
export const QuoteSpotlightShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });
  const quote = String(shot.data.quote || "History remembers the systems nobody noticed.");
  const author = String(shot.data.author || "ARCHIVAL SOURCE");

  return (
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", padding: "96px 150px", boxSizing: "border-box" }}>
      <div style={{ width: "100%", maxWidth: 1360, background: dna.palette.surface, borderLeft: `14px solid ${dna.palette.accent}`, padding: "64px 74px", boxSizing: "border-box", boxShadow: "0 34px 86px rgba(0,0,0,0.72)", opacity: pop, transform: `translateY(${((1 - pop) * 50).toFixed(1)}px)` }}>
        <div style={{ fontFamily: fontFor(quote, "body", dna), fontSize: hasSinhala(quote) ? 44 : 52, lineHeight: 1.38, fontWeight: 700, color: dna.palette.text }}>
          “{quote}”
        </div>
        <div style={{ marginTop: 34, fontFamily: fontFor(author, "mono", dna), fontSize: 26, fontWeight: 700, color: dna.palette.accent, letterSpacing: hasSinhala(author) ? "0.02em" : "0.12em" }}>
          — {author}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 13. timeline_rail (Kinetic Horizontal Timeline Zooming Across Key Years)
// ============================================================================
export const TimelineRailShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const lineP = interpolate(localS, [0.1, Math.min(durS * 0.75, 1.3)], [0, 1], { ...clamp, easing: easeOut });
  const title = String(shot.data.title || "KEY TIMELINE");
  const events: { year: string; label: string; highlight?: boolean }[] = Array.isArray(shot.data.events) && shot.data.events.length >= 2
    ? shot.data.events.slice(0, 4)
    : [
        { year: "1946", label: "FOUNDED" },
        { year: "1979", label: "BREAKTHROUGH", highlight: true },
        { year: "1994", label: "GLOBAL SCALE" },
      ];

  return (
    <AbsoluteFill style={{ display: "flex", flexDirection: "column", justifyContent: "center", padding: "88px 120px", boxSizing: "border-box" }}>
      <div style={{ fontFamily: fontFor(title, "display", dna), fontWeight: 700, fontSize: 58, color: dna.palette.text, marginBottom: 70, textTransform: textCase(title, dna) }}>
        {title}
      </div>
      <div style={{ position: "relative", height: 420, display: "flex", alignItems: "center", justifyContent: "space-between" }}>
        <div style={{ position: "absolute", left: 0, top: "50%", width: `${(lineP * 100).toFixed(1)}%`, height: 8, background: dna.palette.accent, transform: "translateY(-50%)" }} />
        {events.map((ev, i) => {
          const ep = spring({ frame: Math.max(0, localFrame - i * 5), fps, config: { damping: 13, stiffness: 210, mass: 0.7 } });
          return (
            <div key={i} style={{ position: "relative", width: 340, display: "flex", flexDirection: "column", alignItems: "center", textAlign: "center", opacity: ep, transform: `translateY(${((1 - ep) * 44).toFixed(1)}px)` }}>
              <div style={{ fontFamily: fontFor(ev.year, "display", dna), fontWeight: 700, fontSize: 64, color: ev.highlight ? dna.palette.accent : dna.palette.text, marginBottom: 24 }}>
                {ev.year}
              </div>
              <div style={{ width: 34, height: 34, borderRadius: "50%", background: ev.highlight ? dna.palette.accent : dna.palette.accent2, border: `6px solid ${dna.palette.bg}`, marginBottom: 24 }} />
              <div style={{ background: dna.palette.surface, border: `2px solid ${ev.highlight ? dna.palette.accent : "rgba(255,255,255,0.18)"}`, padding: "16px 22px", fontFamily: fontFor(ev.label, "mono", dna), fontWeight: 700, fontSize: 23, color: dna.palette.text }}>
                {ev.label}
              </div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 14. photo_montage (Dynamic 2-Photo Fast Editorial Evidence Cut)
// ============================================================================
export const PhotoMontageShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localS, durS, localFrame } = useShotClock(shot);
  const p1 = spring({ frame: localFrame, fps, config: { damping: 13, stiffness: 210, mass: 0.7 } });
  const p2 = spring({ frame: Math.max(0, localFrame - Math.round(durS * 0.35 * fps)), fps, config: { damping: 13, stiffness: 210, mass: 0.7 } });
  const imgA = safeImg(shot.photo?.src);
  const imgB = safeImg(shot.photo2?.src);
  const lblA = String(shot.data.label_a || shot.photo?.caption || "EVIDENCE A");
  const lblB = String(shot.data.label_b || shot.photo2?.caption || "EVIDENCE B");

  return (
    <AbsoluteFill style={{ padding: "92px 115px", boxSizing: "border-box", display: "flex", flexDirection: "row", gap: 44, alignItems: "center" }}>
      <div style={{ flex: 1, height: 760, background: dna.palette.paper, padding: 20, boxSizing: "border-box", boxShadow: "0 34px 76px rgba(0,0,0,0.72)", transform: `rotate(-1.8deg) scale(${(0.9 + 0.1 * p1).toFixed(3)})`, opacity: p1, position: "relative" }}>
        {imgA ? <Img src={imgA} style={{ width: "100%", height: "calc(100% - 54px)", objectFit: "cover" }} /> : null}
        <div style={{ marginTop: 14, fontFamily: fontFor(lblA, "mono", dna), fontWeight: 700, fontSize: 22, color: dna.palette.ink }}>{lblA}</div>
      </div>
      <div style={{ flex: 1, height: 760, background: dna.palette.paper, padding: 20, boxSizing: "border-box", boxShadow: "0 34px 76px rgba(0,0,0,0.72)", transform: `rotate(1.8deg) scale(${(0.9 + 0.1 * p2).toFixed(3)})`, opacity: p2, position: "relative" }}>
        {imgB ? <Img src={imgB} style={{ width: "100%", height: "calc(100% - 54px)", objectFit: "cover" }} /> : imgA ? <Img src={imgA} style={{ width: "100%", height: "calc(100% - 54px)", objectFit: "cover", filter: "contrast(1.2) grayscale(0.6)" }} /> : null}
        <div style={{ marginTop: 14, fontFamily: fontFor(lblB, "mono", dna), fontWeight: 700, fontSize: 22, color: dna.palette.accent }}>{lblB}</div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// 15. verdict_stamp (High-Impact Closing Frame + Slamming Stamp)
// ============================================================================
export const VerdictStampShot: React.FC<ShotProps> = ({ shot, dna }) => {
  const { fps, localFrame } = useShotClock(shot);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });
  const stampP = spring({ frame: Math.max(0, localFrame - 7), fps, config: { damping: 12, stiffness: 400, mass: 0.5 } });
  const title = String(shot.data.headline || "THE FINAL LESSON");
  const stamp = String(shot.data.verdict_stamp || "CASE CLOSED");
  const imgSrc = safeImg(shot.photo?.src);

  return (
    <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", padding: "96px 140px", boxSizing: "border-box" }}>
      {imgSrc ? (
        <AbsoluteFill style={{ opacity: 0.24 }}>
          <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(0.6) contrast(1.2)" }} />
        </AbsoluteFill>
      ) : null}
      <div style={{ position: "relative", textAlign: "center", display: "flex", flexDirection: "column", alignItems: "center", gap: 38, maxWidth: 1420 }}>
        <div style={{ fontFamily: fontFor(title, "display", dna), fontWeight: 700, fontSize: hasSinhala(title) ? 68 : 88, lineHeight: 1.08, color: dna.palette.text, textTransform: textCase(title, dna), opacity: pop }}>
          {title}
        </div>
        <div
          style={{
            border: `8px solid ${dna.palette.accent}`,
            outline: `3px solid ${dna.palette.accent}`,
            outlineOffset: 7,
            color: dna.palette.accent,
            background: "rgba(0,0,0,0.52)",
            fontFamily: fontFor(stamp, "mono", dna),
            fontWeight: 700,
            fontSize: hasSinhala(stamp) ? 58 : 74,
            letterSpacing: hasSinhala(stamp) ? "0.02em" : "0.14em",
            padding: "12px 38px",
            transform: `rotate(-6deg) scale(${interpolate(stampP, [0, 1], [2.2, 1]).toFixed(3)})`,
            opacity: interpolate(stampP, [0, 0.35], [0, 1], clamp),
          }}
        >
          {stamp}
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const renderShot = (shot: V6Shot, dna: ChannelDNA, mapData: MapData) => {
  switch (shot.type) {
    case "impact_hook":
      return <ImpactHookShot shot={shot} dna={dna} mapData={mapData} />;
    case "zdepth_cutout":
      return <ZDepthCutoutShot shot={shot} dna={dna} mapData={mapData} />;
    case "stat_slam":
      return <StatSlamShot shot={shot} dna={dna} mapData={mapData} />;
    case "split_compare":
      return <SplitCompareShot shot={shot} dna={dna} mapData={mapData} />;
    case "doc_highlighter":
      return <DocHighlighterShot shot={shot} dna={dna} mapData={mapData} />;
    case "bar_chart_live":
      return <BarChartLiveShot shot={shot} dna={dna} mapData={mapData} />;
    case "line_chart_surge":
      return <LineChartSurgeShot shot={shot} dna={dna} mapData={mapData} />;
    case "node_web_3d":
      return <NodeWeb3DShot shot={shot} dna={dna} mapData={mapData} />;
    case "geo_map_flight":
      return <GeoMapFlightShot shot={shot} dna={dna} mapData={mapData} />;
    case "blueprint_draw":
      return <BlueprintDrawShot shot={shot} dna={dna} mapData={mapData} />;
    case "newspaper_flash":
      return <NewspaperFlashShot shot={shot} dna={dna} mapData={mapData} />;
    case "quote_spotlight":
      return <QuoteSpotlightShot shot={shot} dna={dna} mapData={mapData} />;
    case "timeline_rail":
      return <TimelineRailShot shot={shot} dna={dna} mapData={mapData} />;
    case "photo_montage":
      return <PhotoMontageShot shot={shot} dna={dna} mapData={mapData} />;
    case "verdict_stamp":
      return <VerdictStampShot shot={shot} dna={dna} mapData={mapData} />;
    default:
      return <ImpactHookShot shot={shot} dna={dna} mapData={mapData} />;
  }
};
