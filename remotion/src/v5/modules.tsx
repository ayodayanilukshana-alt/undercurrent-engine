// UNDERCURRENT V5 — 12 Modular Senior-Editor Spatial Set-Pieces
// Every module renders at any dynamic (x, y) world coordinate assigned by the AI Director.
// ZERO React hooks after any `return null` — audited for 100% deterministic Remotion rendering.

import React from "react";
import { Easing, Img, interpolate, spring, staticFile } from "remotion";
import {
  K,
  PenPath,
  Pin,
  Roll,
  Stamp,
  StringLine,
  TapeStrip,
  TypeLabel,
  WPrint,
  clamp,
  ease,
  hasSinhala,
  pickFont,
  pinAt,
  printBox,
  safeAsset,
  usePop,
  useProg,
  useSec,
  useWorld,
  wobblyEllipse,
} from "./primitives";

export interface SceneAsset {
  src: string;
  aspect: number;
  caption?: string;
}

export interface MapData {
  w: number;
  h: number;
  proj: { lon0: number; latTop: number; c: number; k: number };
  shapes: Record<string, string>;
}

export interface ModuleNode {
  id: string;
  type:
    | "date_roll_hero"
    | "magnates_impact_title"
    | "archival_print_pair"
    | "magnates_cutout_stage"
    | "spotlight_stat"
    | "evidence_doc_highlight"
    | "network_node_graph"
    | "financial_bar_compare"
    | "blueprint_schematic"
    | "envelope_dispatch"
    | "living_geo_map"
    | "evidence_string_board";
  x: number;
  y: number;
  t0: number;
  t1: number;
  data: Record<string, any>;
}

// ============================================================================
// 1. DateRollHero (Vintage / Noir rolling year + hairlines + eyebrow + badge)
// ============================================================================
export const DateRollHero: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { s } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const dur = Math.max(2, t1 - t0);
  const tYear = t0 + 0.55;
  const tYearEnd = Math.min(t1 - 0.5, t0 + 1.55);
  const rule = useProg(tYear, 0.5);
  const dot = interpolate(s, [tYearEnd, tYearEnd + 0.14], [0, 1], clamp);
  const yOp = interpolate(s, [tYear - 0.08, tYear + 0.16], [0, 1], clamp);

  const eyebrow = String(data.eyebrow || "ARCHIVE FILE");
  const subtitle = String(data.subtitle || "");
  const yearFrom = Number(data.year_from ?? 1900);
  const yearTo = Number(data.year_to ?? 1925);

  return (
    <div style={{ position: "absolute", left: x - 960, top: y - 540, width: 1920, height: 1080 }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          width: 1920,
          top: 345,
          textAlign: "center",
          fontFamily: pickFont(eyebrow, "mono", W),
          fontWeight: 700,
          fontSize: 32,
          letterSpacing: hasSinhala(eyebrow) ? "0.02em" : "0.18em",
          color: W.color.title,
          opacity: interpolate(s, [t0, t0 + 0.35], [0, 0.92], clamp),
        }}
      >
        {eyebrow}
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          width: 1920,
          top: 418,
          textAlign: "center",
          fontFamily: pickFont(String(yearTo), W.motion.headlineStyle === "condensed_impact" ? "display" : "serif", W),
          fontWeight: 700,
          fontSize: 188,
          color: W.color.title,
          opacity: yOp,
          textShadow: "0 10px 36px rgba(0,0,0,0.72)",
        }}
      >
        <Roll from={yearFrom} to={yearTo} t={tYear} t2={tYearEnd} />
        <span style={{ color: W.color.accent, opacity: dot }}>.</span>
      </div>
      <div style={{ position: "absolute", top: 530, left: 960 - 285 - 260 * rule, width: 260 * rule, height: 2.5, background: W.color.muted }} />
      <div style={{ position: "absolute", top: 530, left: 960 + 285, width: 260 * rule, height: 2.5, background: W.color.muted }} />
      {subtitle ? (
        <div
          style={{
            position: "absolute",
            left: 160,
            right: 160,
            top: 660,
            display: "flex",
            justifyContent: "center",
          }}
        >
          <div
            style={{
              background: W.color.accent,
              color: W.color.tapeText,
              fontFamily: pickFont(subtitle, "mono", W),
              fontWeight: 700,
              fontSize: 28,
              letterSpacing: hasSinhala(subtitle) ? "0.02em" : "0.12em",
              padding: "10px 26px",
              boxShadow: "0 8px 24px rgba(0,0,0,0.55)",
              opacity: interpolate(s, [t0 + dur * 0.42, t0 + dur * 0.52], [0, 1], clamp),
              transform: `translateY(${interpolate(s, [t0 + dur * 0.42, t0 + dur * 0.55], [16, 0], clamp)}px)`,
            }}
          >
            {subtitle}
          </div>
        </div>
      ) : null}
    </div>
  );
};

// ============================================================================
// 2. MagnatesImpactTitle (Full-bleed real photo + bold condensed kinetic words!)
// ============================================================================
export const MagnatesImpactTitle: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, s, fr, fps } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const pop = usePop(t0, 14, 200, 0.7);
  const subPop = useProg(t0 + 0.45, 0.45, ease);
  const zoom = interpolate(s, [t0, t1], [1.0, 1.1], clamp);

  if (f < fr(t0 - 0.15)) return null;

  const photo: SceneAsset | undefined = data.photo;
  const line1 = String(data.headline_top || data.eyebrow || "THE UNTOLD STORY");
  const line2 = String(data.headline_accent || data.subtitle || "MILLIONS AT STAKE");
  const badge = String(data.badge || "");

  return (
    <div style={{ position: "absolute", left: x - 960, top: y - 540, width: 1920, height: 1080, overflow: "hidden" }}>
      {photo?.src ? (
        <div
          style={{
            position: "absolute",
            inset: 64,
            overflow: "hidden",
            boxShadow: "0 34px 80px rgba(0,0,0,0.8)",
            border: `2px solid rgba(${W.color.accentRgb},0.35)`,
          }}
        >
          <Img
            src={safeAsset(photo.src)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${zoom.toFixed(4)})`,
              filter: "contrast(1.16) brightness(0.62)",
            }}
          />
          <div
            style={{
              position: "absolute",
              inset: 0,
              background: `linear-gradient(180deg, rgba(0,0,0,0.22) 0%, rgba(0,0,0,0.52) 55%, rgba(0,0,0,0.88) 100%)`,
            }}
          />
        </div>
      ) : null}

      {W.surface.hardware === "tape_green" || W.surface.hardware === "tape_red" ? (
        <>
          <TapeStrip x={210} y={84} w={210} h={46} rot={-12} />
          <TapeStrip x={1710} y={92} w={195} h={44} rot={11} />
        </>
      ) : null}

      <div
        style={{
          position: "absolute",
          left: 140,
          right: 140,
          bottom: 130,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          textAlign: "center",
          gap: 14,
        }}
      >
        {badge ? (
          <div
            style={{
              background: W.color.accent,
              color: W.color.tapeText,
              fontFamily: pickFont(badge, "mono", W),
              fontWeight: 700,
              fontSize: 24,
              letterSpacing: hasSinhala(badge) ? "0.02em" : "0.14em",
              padding: "6px 20px",
              opacity: pop,
            }}
          >
            {badge}
          </div>
        ) : null}
        <div
          style={{
            fontFamily: pickFont(line1, "display", W),
            fontWeight: 700,
            fontSize: hasSinhala(line1) ? 78 : 108,
            lineHeight: 1.04,
            color: W.color.title,
            textTransform: hasSinhala(line1) ? "none" : "uppercase",
            textShadow: "0 10px 30px rgba(0,0,0,0.85)",
            transform: `translateY(${((1 - pop) * 55).toFixed(1)}px) scale(${(0.92 + 0.08 * pop).toFixed(3)})`,
            opacity: pop,
          }}
        >
          {line1}
        </div>
        <div
          style={{
            fontFamily: pickFont(line2, "display", W),
            fontWeight: 700,
            fontSize: hasSinhala(line2) ? 68 : 92,
            lineHeight: 1.05,
            color: W.color.accent,
            textTransform: hasSinhala(line2) ? "none" : "uppercase",
            textShadow: `0 6px 28px rgba(${W.color.accentRgb},0.55), 0 8px 24px rgba(0,0,0,0.85)`,
            opacity: subPop,
            transform: `translateY(${((1 - subPop) * 32).toFixed(1)}px)`,
          }}
        >
          {line2}
        </div>
      </div>
    </div>
  );
};

// ============================================================================
// 3. ArchivalPrintPair (1 or 2 real photos dropping onto desk + shrink-aside + pen circle)
// ============================================================================
export const ArchivalPrintPair: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const dur = Math.max(2.5, t1 - t0);
  const tMid = t0 + dur * 0.48;

  const p1: SceneAsset = data.photo_a || { src: "v5/p1.jpg", aspect: 1.333, caption: "ARCHIVE A" };
  const p2: SceneAsset | undefined = data.photo_b;

  const p1W = p2 ? 700 : 860;
  const p1Box = printBox(p1W, p1.aspect);
  const p1Keys: K[] = p2
    ? [
        { t: t0, x: x - 60, y: y - 10, s: 1, r: -2.0 },
        { t: tMid - 0.12, x: x - 60, y: y - 10, s: 1, r: -2.0 },
        { t: tMid + 0.55, x: x - 440, y: y - 55, s: 0.64, r: -5.8 },
      ]
    : [{ t: t0, x, y, s: 1, r: -1.6 }];

  const p2Keys: K[] = [{ t: tMid, x: x + 310, y: y + 45, s: 1, r: 2.1 }];

  return (
    <>
      <WPrint src={p1.src} aspect={p1.aspect} w={p1W} keys={p1Keys} t0={t0} from={[-150, 210, 8]} caption={p1.caption}>
        <svg width={p1Box.W} height={p1Box.H} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <PenPath
            d={wobblyEllipse(p1Box.W * 0.5, p1Box.H * 0.46, p1Box.W * 0.34, p1Box.H * 0.25, 4)}
            t={t0 + Math.min(1.6, dur * 0.28)}
            dur={0.52}
            width={5.5}
          />
        </svg>
        <TypeLabel text={String(data.label_a || "")} t={t0 + 0.25} cps={24} size={24} style={{ left: -26, top: -48 }} />
        <TypeLabel text={String(data.label_b || "")} t={t0 + 0.9} cps={24} size={22} accent style={{ left: -26, top: -4 }} />
      </WPrint>

      {p2 ? (
        <WPrint src={p2.src} aspect={p2.aspect} w={660} keys={p2Keys} t0={tMid} from={[240, -90, 9]} caption={p2.caption}>
          <TypeLabel text={String(data.label_c || p2.caption || "")} t={tMid + 0.35} cps={24} size={23} style={{ left: -20, top: -44 }} />
        </WPrint>
      ) : null}
    </>
  );
};

// ============================================================================
// 4. MagnatesCutoutStage (Dramatic photo + giant 2-color kinetic typography + masking tape)
// ============================================================================
export const MagnatesCutoutStage: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, s, fr } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const pop = usePop(t0, 14, 210, 0.7);
  const w1 = useProg(t0 + 0.3, 0.4, ease);
  const w2 = useProg(t0 + 0.75, 0.45, ease);
  const drift = interpolate(s, [t0, t1], [0, -18], clamp);

  if (f < fr(t0 - 0.1)) return null;

  const photo: SceneAsset = data.photo || { src: "v5/p1.jpg", aspect: 1.333 };
  const topWords = String(data.top_words || "AGAINST ALL ODDS");
  const bottomWords = String(data.bottom_words || "AN EMPIRE IS BORN");
  const kicker = String(data.kicker || "");

  return (
    <div style={{ position: "absolute", left: x - 860, top: y - 470, width: 1720, height: 940 }}>
      {/* Accent glow backdrop card */}
      <div
        style={{
          position: "absolute",
          left: 60,
          top: 60,
          width: 780,
          height: 820,
          background: `radial-gradient(circle at 50% 45%, rgba(${W.color.accentRgb},0.34), rgba(0,0,0,0.85) 75%)`,
          border: `3px solid rgba(${W.color.accentRgb},0.65)`,
          boxShadow: "0 34px 70px rgba(0,0,0,0.75)",
          transform: `rotate(-1.8deg) scale(${(0.9 + 0.1 * pop).toFixed(3)}) translateY(${drift.toFixed(1)}px)`,
          opacity: pop,
          overflow: "hidden",
        }}
      >
        <Img
          src={safeAsset(photo.src)}
          style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.22) saturate(0.25)" }}
        />
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(180deg, rgba(0,0,0,0.05) 45%, rgba(${W.color.accentRgb},0.28) 100%)`,
          }}
        />
      </div>
      <TapeStrip x={150} y={64} w={175} h={42} rot={-22} />
      <TapeStrip x={770} y={850} w={175} h={42} rot={-18} />

      {/* Giant stacked kinetic display text on the right */}
      <div
        style={{
          position: "absolute",
          left: 890,
          top: 120,
          width: 790,
          display: "flex",
          flexDirection: "column",
          gap: 22,
        }}
      >
        {kicker ? (
          <div
            style={{
              alignSelf: "flex-start",
              background: W.color.tape,
              borderLeft: `6px solid ${W.color.accent}`,
              color: W.color.tapeText,
              fontFamily: pickFont(kicker, "mono", W),
              fontWeight: 700,
              fontSize: 24,
              padding: "8px 18px",
              letterSpacing: hasSinhala(kicker) ? "0.02em" : "0.12em",
              opacity: w1,
            }}
          >
            {kicker}
          </div>
        ) : null}
        <div
          style={{
            fontFamily: pickFont(topWords, "display", W),
            fontWeight: 700,
            fontSize: hasSinhala(topWords) ? 66 : 92,
            lineHeight: 1.05,
            color: W.color.title,
            textTransform: hasSinhala(topWords) ? "none" : "uppercase",
            textShadow: "0 8px 26px rgba(0,0,0,0.8)",
            opacity: w1,
            transform: `translateX(${((1 - w1) * 60).toFixed(1)}px)`,
          }}
        >
          {topWords}
        </div>
        <div
          style={{
            fontFamily: pickFont(bottomWords, "display", W),
            fontWeight: 700,
            fontSize: hasSinhala(bottomWords) ? 68 : 96,
            lineHeight: 1.04,
            color: W.color.accent,
            textTransform: hasSinhala(bottomWords) ? "none" : "uppercase",
            textShadow: `0 6px 28px rgba(${W.color.accentRgb},0.5), 0 8px 22px rgba(0,0,0,0.85)`,
            opacity: w2,
            transform: `translateX(${((1 - w2) * 75).toFixed(1)}px)`,
          }}
        >
          {bottomWords}
        </div>
        {data.caption ? (
          <div
            style={{
              marginTop: 12,
              fontFamily: pickFont(String(data.caption), "serif", W),
              fontSize: 30,
              lineHeight: 1.4,
              color: W.color.muted,
              opacity: w2,
            }}
          >
            {String(data.caption)}
          </div>
        ) : null}
      </div>
    </div>
  );
};

// ============================================================================
// 5. SpotlightSilhouetteStat (Diagonal volumetric beam + giant rolling figure — $4 BILLION / 2,781)
// ============================================================================
export const SpotlightSilhouetteStat: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, fr } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const pop = usePop(t0, 15, 200, 0.75);
  const barP = useProg(t0 + 0.2, Math.max(0.6, (t1 - t0) * 0.45), ease);

  if (f < fr(t0 - 0.1)) return null;

  const fromVal = Number(data.from ?? 0);
  const toVal = Number(data.to ?? 100);
  const prefix = String(data.prefix || "");
  const suffix = String(data.suffix || "");
  const unit = String(data.unit || "");
  const eyebrow = String(data.eyebrow || "KEY METRIC");
  const sublabel = String(data.sublabel || "");
  const tRollEnd = Math.min(t1 - 0.4, t0 + Math.max(1.0, (t1 - t0) * 0.55));
  const useGreenMoney = prefix.includes("$") || unit.toLowerCase().includes("billion") || unit.toLowerCase().includes("million");
  const numColor = useGreenMoney ? W.color.accent2 : W.color.accent;

  return (
    <div style={{ position: "absolute", left: x - 620, top: y - 340, width: 1240, height: 680 }}>
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: W.color.cardBg,
          border: `2px solid rgba(${W.color.accentRgb},0.38)`,
          borderLeft: `12px solid ${numColor}`,
          boxShadow: "0 36px 86px rgba(0,0,0,0.82)",
          padding: "56px 68px",
          boxSizing: "border-box",
          transform: `translateY(${((1 - pop) * 90).toFixed(1)}px) scale(${(0.94 + 0.06 * pop).toFixed(3)})`,
          opacity: pop,
          overflow: "hidden",
        }}
      >
        {/* Dramatic diagonal volumetric beam inside card */}
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: `linear-gradient(125deg, rgba(${W.color.accentRgb},0.22) 0%, transparent 55%)`,
            pointerEvents: "none",
          }}
        />
        <TapeStrip x={1080} y={24} w={180} h={42} rot={14} />

        <div
          style={{
            position: "relative",
            fontFamily: pickFont(eyebrow, "mono", W),
            fontWeight: 700,
            fontSize: 26,
            color: W.color.muted,
            letterSpacing: hasSinhala(eyebrow) ? "0.02em" : "0.14em",
            marginBottom: 22,
          }}
        >
          {eyebrow}
        </div>

        <div
          style={{
            position: "relative",
            display: "flex",
            alignItems: "baseline",
            gap: 26,
            flexWrap: "wrap",
            fontFamily: pickFont(unit || prefix, "display", W),
            fontWeight: 700,
            fontSize: 146,
            lineHeight: 1.0,
            color: numColor,
            textShadow: "0 10px 34px rgba(0,0,0,0.7)",
          }}
        >
          <Roll from={fromVal} to={toVal} t={t0 + 0.15} t2={tRollEnd} prefix={prefix} suffix={suffix} comma />
          {unit ? (
            <span style={{ fontSize: 54, color: W.color.title, letterSpacing: "0.04em" }}>{unit}</span>
          ) : null}
        </div>

        <div style={{ position: "relative", marginTop: 38, height: 14, width: "100%", background: "rgba(255,255,255,0.12)" }}>
          <div style={{ height: "100%", width: `${(barP * 100).toFixed(1)}%`, background: numColor }} />
        </div>

        {sublabel ? (
          <div
            style={{
              position: "relative",
              marginTop: 28,
              fontFamily: pickFont(sublabel, "serif", W),
              fontSize: 30,
              lineHeight: 1.4,
              color: W.color.title,
            }}
          >
            {sublabel}
          </div>
        ) : null}

        {data.stamp ? <Stamp text={String(data.stamp)} t={tRollEnd + 0.12} x={1000} y={135} rot={-11} size={38} /> : null}
      </div>
    </div>
  );
};

// ============================================================================
// 6. EvidenceDocumentHighlight (Archival document with TRUE inline word highlight)
// ============================================================================
export const EvidenceDocumentHighlight: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, s, fr } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const pop = usePop(t0, 15, 160, 0.85);

  if (f < fr(t0 - 0.1)) return null;

  const segments: { text: string; highlight?: boolean }[] = Array.isArray(data.segments)
    ? data.segments
    : [{ text: String(data.quote || "Verified historical record.") }];

  let hlIdx = 0;
  const header = String(data.header || "ARCHIVAL RECORD");
  const dateLabel = String(data.date_label || "");

  return (
    <div
      style={{
        position: "absolute",
        left: x - 520,
        top: y - 300,
        width: 1040,
        padding: "48px 58px 56px",
        boxSizing: "border-box",
        background: W.color.paperEdge,
        boxShadow: "0 32px 76px rgba(0,0,0,0.75)",
        borderTop: `9px solid ${W.color.accent}`,
        transform: `translateY(${((1 - pop) * 130).toFixed(1)}px) rotate(${(-1.2 + (1 - pop) * 4).toFixed(2)}deg)`,
        opacity: Math.min(1, pop * 2.4),
      }}
    >
      <Img
        src={staticFile("v5/paper.jpg")}
        style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.42, mixBlendMode: "multiply", pointerEvents: "none" }}
      />
      <div
        style={{
          position: "relative",
          display: "flex",
          justifyContent: "space-between",
          borderBottom: "2px solid rgba(30,24,18,0.28)",
          paddingBottom: 14,
          marginBottom: 28,
          fontFamily: pickFont(header, "mono", W),
          fontSize: 22,
          fontWeight: 700,
          color: W.color.accent,
          letterSpacing: hasSinhala(header) ? "0.02em" : "0.1em",
        }}
      >
        <span>{header}</span>
        <span style={{ color: W.color.inkSoft }}>{dateLabel}</span>
      </div>
      <div
        style={{
          position: "relative",
          fontFamily: pickFont(segments.map((sg) => sg.text).join(" "), "serif", W),
          fontSize: 36,
          lineHeight: 1.56,
          color: W.color.ink,
        }}
      >
        {segments.map((seg, i) => {
          if (!seg.highlight) return <span key={i}>{seg.text}</span>;
          const hStart = t0 + 0.65 + hlIdx * 0.95;
          hlIdx += 1;
          const hp = interpolate(s, [hStart, hStart + 0.36], [0, 1], { ...clamp, easing: ease });
          return (
            <span
              key={i}
              style={{
                display: "inline",
                padding: "2px 9px",
                margin: "0 2px",
                borderRadius: 3,
                color: hp > 0.35 ? "#ffffff" : W.color.ink,
                fontWeight: 700,
                backgroundImage: `linear-gradient(90deg, ${W.color.accent} ${(hp * 100).toFixed(1)}%, transparent ${(hp * 100).toFixed(1)}%)`,
                boxDecorationBreak: "clone",
                WebkitBoxDecorationBreak: "clone",
              }}
            >
              {seg.text}
            </span>
          );
        })}
      </div>
      {data.stamp ? <Stamp text={String(data.stamp)} t={t0 + Math.max(1.8, (t1 - t0) * 0.65)} x={840} y={400} rot={-10} size={38} /> : null}
    </div>
  );
};

// ============================================================================
// 7. NetworkNodeGraph (Animated hub & circular node network — Magnates / Wealth style!)
// ============================================================================
export const NetworkNodeGraph: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, fr, fps } = useSec();
  const W = useWorld();
  const { t0, x, y, data } = node;
  const ringP = useProg(t0 + 0.15, 0.85, ease);
  const centerPop = usePop(t0, 14, 210, 0.7);

  if (f < fr(t0 - 0.1)) return null;

  const centerTitle = String(data.center_label || "CORE HUB");
  const title = String(data.title || "HIDDEN NETWORK");
  const nodes: string[] = Array.isArray(data.nodes) && data.nodes.length >= 3
    ? data.nodes.slice(0, 6).map(String)
    : ["NODE A", "NODE B", "NODE C", "NODE D", "NODE E", "NODE F"];
  const cx = 620;
  const cy = 440;
  const R = 285;

  return (
    <div style={{ position: "absolute", left: x - 620, top: y - 420, width: 1240, height: 840 }}>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 0,
          textAlign: "center",
          fontFamily: pickFont(title, "display", W),
          fontWeight: 700,
          fontSize: 54,
          color: W.color.title,
          letterSpacing: hasSinhala(title) ? "0.02em" : "0.08em",
        }}
      >
        {title}
      </div>
      <svg width={1240} height={840} style={{ position: "absolute", inset: 0 }}>
        <circle
          cx={cx}
          cy={cy}
          r={R}
          fill="none"
          stroke={`rgba(${W.color.accentRgb},0.55)`}
          strokeWidth={4}
          strokeDasharray="12 10"
          opacity={ringP}
        />
        {nodes.map((lbl, idx) => {
          const ang = -Math.PI / 2 + (idx / nodes.length) * Math.PI * 2;
          const nx = cx + Math.cos(ang) * R;
          const ny = cy + Math.sin(ang) * R;
          const ti = t0 + 0.25 + idx * 0.18;
          const np = f < fr(ti) ? 0 : spring({ frame: f - fr(ti), fps, config: W.motion.spring });
          return (
            <g key={idx} opacity={np}>
              <line x1={cx} y1={cy} x2={cx + (nx - cx) * np} y2={cy + (ny - cy) * np} stroke={`rgba(${W.color.accentRgb},0.7)`} strokeWidth={3} />
              <circle cx={nx} cy={ny} r={54 * np} fill={W.color.cardBg} stroke={W.color.accent} strokeWidth={4} />
              <text
                x={nx}
                y={ny + 7}
                textAnchor="middle"
                fontFamily={pickFont(lbl, "mono", W)}
                fontWeight={700}
                fontSize={19}
                fill={W.color.title}
              >
                {lbl.slice(0, 14)}
              </text>
            </g>
          );
        })}
        <g transform={`translate(${cx},${cy}) scale(${centerPop})`}>
          <circle r={96} fill={W.color.accent} stroke={W.color.title} strokeWidth={4} />
          <text
            x={0}
            y={8}
            textAnchor="middle"
            fontFamily={pickFont(centerTitle, "display", W)}
            fontWeight={700}
            fontSize={28}
            fill={W.color.tapeText}
          >
            {centerTitle.slice(0, 14)}
          </text>
        </g>
      </svg>
    </div>
  );
};

// ============================================================================
// 8. FinancialBarCompare (Animated multi-bar scale comparison)
// ============================================================================
export const FinancialBarCompare: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, s, fr } = useSec();
  const W = useWorld();
  const { t0, x, y, data } = node;
  const pop = usePop(t0, 15, 190, 0.78);

  if (f < fr(t0 - 0.1)) return null;

  const title = String(data.title || "BY THE NUMBERS");
  const rawBars: { label: string; value: number; display?: string; highlight?: boolean }[] = Array.isArray(data.bars) && data.bars.length > 0
    ? data.bars.slice(0, 5)
    : [
        { label: "BEFORE", value: 25, display: "25%" },
        { label: "AFTER", value: 92, display: "92%", highlight: true },
      ];
  const maxVal = Math.max(1, ...rawBars.map((b) => Number(b.value) || 1));

  return (
    <div
      style={{
        position: "absolute",
        left: x - 620,
        top: y - 340,
        width: 1240,
        padding: "48px 60px",
        boxSizing: "border-box",
        background: W.color.cardBg,
        border: `2px solid rgba(${W.color.accentRgb},0.35)`,
        boxShadow: "0 34px 76px rgba(0,0,0,0.8)",
        opacity: pop,
        transform: `translateY(${((1 - pop) * 70).toFixed(1)}px)`,
      }}
    >
      <div
        style={{
          fontFamily: pickFont(title, "display", W),
          fontWeight: 700,
          fontSize: 52,
          color: W.color.title,
          marginBottom: 38,
          letterSpacing: hasSinhala(title) ? "0.02em" : "0.06em",
        }}
      >
        {title}
      </div>
      <div style={{ display: "flex", flexDirection: "column", gap: 28 }}>
        {rawBars.map((b, i) => {
          const bStart = t0 + 0.25 + i * 0.22;
          const bp = interpolate(s, [bStart, bStart + 0.7], [0, 1], { ...clamp, easing: ease });
          const pct = Math.max(6, (Number(b.value) / maxVal) * 100) * bp;
          const fill = b.highlight ? W.color.accent : W.color.accent2;
          return (
            <div key={i}>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  marginBottom: 10,
                  fontFamily: pickFont(b.label, "mono", W),
                  fontSize: 25,
                  fontWeight: 700,
                  color: W.color.title,
                }}
              >
                <span>{b.label}</span>
                <span style={{ color: fill }}>{b.display ?? String(b.value)}</span>
              </div>
              <div style={{ height: 30, width: "100%", background: "rgba(255,255,255,0.1)", overflow: "hidden" }}>
                <div style={{ height: "100%", width: `${pct.toFixed(1)}%`, background: fill }} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

// ============================================================================
// 9. BlueprintSchematic (Dynamic stroke-drawn 2D engineering/concept blueprint)
// ============================================================================
export const BlueprintSchematic: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, fr } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const draw1 = useProg(t0, 0.85, ease);
  const draw2 = useProg(t0 + 0.35, 0.9, ease);
  const hl = useProg(t0 + Math.max(0.9, (t1 - t0) * 0.4), 0.55, ease);

  if (f < fr(t0 - 0.1)) return null;

  const shape = String(data.schematic_type || "gears").toLowerCase();
  const statText = String(data.stat_text || "TECHNICAL SCHEMATIC");
  const label = String(data.label || "ENGINEERING DESIGN");
  const photo: SceneAsset | undefined = data.photo;

  const renderVector = () => {
    if (shape === "tower") {
      return (
        <>
          <line x1={70} y1={520} x2={70 + 460 * draw1} y2={520} stroke={W.color.title} strokeWidth={3} />
          <path d="M150,520 Q235,390 278,195 L292,70 L300,45 L308,70 L322,195 Q365,390 450,520" fill="none" stroke={W.color.title} strokeWidth={4.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw1} />
          <path d="M210,520 A90,82 0 0,1 390,520" fill="none" stroke={W.color.title} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
          <line x1={196} y1={395} x2={404} y2={395} stroke={W.color.title} strokeWidth={6} opacity={draw2} />
          <line x1={244} y1={275} x2={356} y2={275} stroke={W.color.title} strokeWidth={5} opacity={draw2} />
        </>
      );
    }
    if (shape === "vault" || shape === "factory") {
      return (
        <>
          <rect x={95} y={180} width={410} height={320} fill="none" stroke={W.color.title} strokeWidth={4.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw1} />
          <circle cx={300} cy={340} r={96} fill="none" stroke={W.color.title} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
          <line x1={300} y1={244} x2={300} y2={436} stroke={W.color.accent} strokeWidth={4} opacity={draw2} />
          <line x1={204} y1={340} x2={396} y2={340} stroke={W.color.accent} strokeWidth={4} opacity={draw2} />
          <path d="M130,180 L130,115 L230,150 L230,115 L330,150 L330,115 L470,180" fill="none" stroke={W.color.title} strokeWidth={3.5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
        </>
      );
    }
    if (shape === "circuit" || shape === "chip") {
      return (
        <>
          <rect x={180} y={180} width={240} height={240} rx={16} fill="none" stroke={W.color.title} strokeWidth={5} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw1} />
          <rect x={235} y={235} width={130} height={130} fill="none" stroke={W.color.accent} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
          {[220, 260, 300, 340, 380].map((v) => (
            <g key={v} opacity={draw2}>
              <line x1={v} y1={110} x2={v} y2={180} stroke={W.color.title} strokeWidth={3.5} />
              <line x1={v} y1={420} x2={v} y2={490} stroke={W.color.title} strokeWidth={3.5} />
              <line x1={110} y1={v} x2={180} y2={v} stroke={W.color.title} strokeWidth={3.5} />
              <line x1={420} y1={v} x2={490} y2={v} stroke={W.color.title} strokeWidth={3.5} />
            </g>
          ))}
        </>
      );
    }
    // Default: precision interlocking gears / mechanical schematic
    return (
      <>
        <circle cx={230} cy={310} r={115} fill="none" stroke={W.color.title} strokeWidth={5} strokeDasharray="18 10" opacity={draw1} />
        <circle cx={230} cy={310} r={45} fill="none" stroke={W.color.accent} strokeWidth={4} pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - draw2} />
        <circle cx={400} cy={220} r={78} fill="none" stroke={W.color.title} strokeWidth={4.5} strokeDasharray="14 8" opacity={draw2} />
        <circle cx={400} cy={220} r={28} fill="none" stroke={W.color.accent} strokeWidth={4} opacity={draw2} />
        <path d="M90,480 L510,480 M120,455 L120,505 M480,455 L480,505" fill="none" stroke={W.color.muted} strokeWidth={3} opacity={draw1} />
      </>
    );
  };

  return (
    <div style={{ position: "absolute", left: x - 680, top: y - 360, width: 1360, height: 720 }}>
      <div
        style={{
          position: "absolute",
          left: photo ? 0 : 340,
          top: 20,
          width: 680,
          height: 680,
          background: "rgba(12,18,26,0.92)",
          border: `2px solid rgba(${W.color.accentRgb},0.45)`,
          boxShadow: "0 30px 70px rgba(0,0,0,0.78)",
          padding: 36,
          boxSizing: "border-box",
        }}
      >
        <div
          style={{
            position: "absolute",
            inset: 0,
            backgroundImage: "linear-gradient(rgba(235,245,255,0.07) 1px, transparent 1px), linear-gradient(90deg, rgba(235,245,255,0.07) 1px, transparent 1px)",
            backgroundSize: "34px 34px",
          }}
        />
        <svg width={608} height={608} viewBox="0 0 600 600" style={{ position: "relative" }}>
          {renderVector()}
          {hl > 0 ? (
            <circle cx={300} cy={300} r={105 * hl} fill={`rgba(${W.color.accentRgb},0.16)`} stroke={W.color.accent} strokeWidth={4} strokeDasharray="10 8" opacity={hl} />
          ) : null}
        </svg>
        <TypeLabel text={statText} t={t0 + 0.2} cps={24} size={20} style={{ left: 26, top: 22 }} />
        <TypeLabel text={label} t={t0 + 0.85} cps={24} size={24} accent style={{ left: 26, bottom: 22 }} />
      </div>

      {photo?.src ? (
        <WPrint
          src={photo.src}
          aspect={photo.aspect}
          w={560}
          keys={[{ t: t0 + 0.35, x: 1050, y: 360, s: 1, r: 2.0 }]}
          t0={t0 + 0.35}
          from={[180, 120, 8]}
          caption={photo.caption}
        />
      ) : null}
    </div>
  );
};

// ============================================================================
// 10. EnvelopeDispatch (Animated fan of stamped dispatches / patents / letters)
// ============================================================================
export const EnvelopeDispatch: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { f, fr, fps } = useSec();
  const W = useWorld();
  const { t0, x, y, data } = node;

  if (f < fr(t0 - 0.1)) return null;

  const labels: string[] = Array.isArray(data.labels) && data.labels.length > 0
    ? data.labels.slice(0, 6).map(String)
    : ["FILE #01", "FILE #02", "FILE #03", "FILE #04", "FILE #05", "FILE #06"];
  const header = String(data.header || "CONFIDENTIAL DISPATCH");

  return (
    <div style={{ position: "absolute", left: x - 540, top: y - 350, width: 1080, height: 700 }}>
      <TypeLabel text={header} t={t0} cps={28} size={26} accent style={{ left: 40, top: 8 }} />
      {labels.map((lbl, i) => {
        const ti = t0 + 0.12 + i * 0.16;
        const p = f < fr(ti) ? 0 : spring({ frame: f - fr(ti), fps, config: W.motion.spring });
        if (p <= 0) return null;
        const col = i % 3;
        const row = Math.floor(i / 3);
        const tx = 40 + col * 340;
        const ty = 95 + row * 265;
        const rot = (i % 2 === 0 ? -2.3 : 2.1) + (1 - p) * 14;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: tx,
              top: ty + (1 - p) * 210,
              width: 308,
              height: 208,
              background: W.color.paperEdge,
              boxShadow: "0 20px 44px rgba(0,0,0,0.65)",
              transform: `rotate(${rot}deg) scale(${0.86 + 0.14 * p})`,
              opacity: Math.min(1, p * 2.5),
              border: "1px solid rgba(40,30,20,0.35)",
              overflow: "hidden",
            }}
          >
            <Img src={staticFile("v5/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", opacity: 0.42, mixBlendMode: "multiply" }} />
            <svg width={308} height={208} style={{ position: "absolute", inset: 0 }}>
              <polyline points="0,0 154,96 308,0" fill="none" stroke="rgba(40,30,20,0.38)" strokeWidth={2.5} />
              <circle cx={154} cy={96} r={16} fill={W.color.accent} />
            </svg>
            <div
              style={{
                position: "absolute",
                left: 20,
                right: 20,
                bottom: 24,
                fontFamily: pickFont(lbl, "mono", W),
                fontWeight: 700,
                fontSize: 20,
                color: W.color.ink,
                borderBottom: "1px solid rgba(40,30,20,0.3)",
                paddingBottom: 6,
              }}
            >
              {lbl}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ============================================================================
// 11. LivingGeoMap (Projected historical GeoJSON map + glowing nations + route + vehicle)
// ============================================================================
const mapXY = (m: MapData, lon: number, lat: number): [number, number] => [
  Math.max(160, Math.min(m.w - 160, (lon - m.proj.lon0) * m.proj.c * m.proj.k)),
  Math.max(160, Math.min(m.h - 160, (m.proj.latTop - lat) * m.proj.k)),
];

const qpt = (a: number[], c: number[], b: number[], u: number) => [
  (1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
  (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1],
];

export const LivingGeoMap: React.FC<{ node: ModuleNode; mapData: MapData }> = ({ node, mapData }) => {
  const { f, s } = useSec();
  const W = useWorld();
  const { t0, t1, x, y, data } = node;
  const dur = Math.max(2.5, t1 - t0);
  const routeP = useProg(t0 + 0.55, dur * 0.55, Easing.inOut(Easing.quad));
  const vehPop = usePop(t0 + 0.65, 10, 220, 0.6);

  const scale = 0.44;
  const pad = 64;
  const mw = mapData.w;
  const mh = mapData.h;
  const shapes = mapData.shapes || {};

  const orig = data.origin || { name: "ORIGIN", lon: 2.35, lat: 48.86 };
  const dest = data.dest || { name: "DEST", lon: 16.37, lat: 48.21 };
  const pA = mapXY(mapData, Number(orig.lon), Number(orig.lat));
  const pB = mapXY(mapData, Number(dest.lon), Number(dest.lat));
  const pC: [number, number] = [(pA[0] + pB[0]) / 2, Math.min(pA[1], pB[1]) - 190];

  const focusList: { key: string; role: string }[] = Array.isArray(data.focus_countries) ? data.focus_countries : [];
  const roleColor = (r: string) => {
    if (r === "defender") return W.map.defender;
    if (r === "ally") return W.map.ally;
    if (r === "neutral") return W.map.neutral;
    return W.map.aggressor;
  };

  const vehU = interpolate(s, [t0 + 0.65, t1 - 0.25], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const vp = qpt(pA, pC, pB, vehU);
  const vp2 = qpt(pA, pC, pB, Math.min(1, vehU + 0.02));
  const vang = (Math.atan2(vp2[1] - vp[1], vp2[0] - vp[0]) * 180) / Math.PI;
  const vehicleType = String(data.vehicle || "plane").toLowerCase();

  const phOrig = ((Math.max(0, s - t0) % 1.2) / 1.2);
  const phDest = ((Math.max(0, s - (t0 + dur * 0.45)) % 1.2) / 1.2);
  const arrowTip = qpt(pA, pC, pB, routeP);
  const arrowPrev = qpt(pA, pC, pB, Math.max(0, routeP - 0.02));
  const arrowAng = (Math.atan2(arrowTip[1] - arrowPrev[1], arrowTip[0] - arrowPrev[0]) * 180) / Math.PI;

  return (
    <div
      style={{
        position: "absolute",
        left: x - (mw * scale) / 2,
        top: y - (mh * scale) / 2,
        width: mw,
        height: mh,
        transform: `scale(${scale})`,
        transformOrigin: "0 0",
      }}
    >
      <div
        style={{
          position: "absolute",
          left: -pad,
          top: -pad,
          width: mw + 2 * pad,
          height: mh + 2 * pad,
          background: W.color.paperEdge,
          boxShadow: "0 44px 96px rgba(0,0,0,0.75)",
          transform: "rotate(-0.5deg)",
        }}
      >
        <Img src={staticFile("v5/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", mixBlendMode: "multiply", opacity: 0.72 }} />
      </div>
      <Img src={staticFile("v5/mapplate.jpg")} style={{ position: "absolute", width: mw, height: mh, filter: W.map.plateFilter }} />

      <svg width={mw} height={mh} style={{ position: "absolute", overflow: "hidden" }}>
        {Object.entries(shapes).map(([name, d]) => (
          <path key={name} d={d} fillRule="evenodd" fill={W.map.landDefault} stroke={W.map.stroke} strokeWidth={2.5} />
        ))}
        {focusList.map((fc, idx) => {
          const d = shapes[fc.key];
          if (!d) return null;
          const ft = t0 + 0.25 + idx * 0.7;
          const fp = interpolate(s, [ft, ft + 0.45], [0, 1], { ...clamp, easing: ease });
          if (fp <= 0) return null;
          const rgb = roleColor(fc.role);
          return (
            <g key={fc.key}>
              <path d={d} fillRule="evenodd" fill={`rgba(${rgb},${(0.45 * fp).toFixed(3)})`} />
              <path d={d} fill="none" stroke={`rgba(${rgb},${(0.95 * fp).toFixed(3)})`} strokeWidth={6} strokeLinejoin="round" />
            </g>
          );
        })}

        {routeP > 0 ? (
          <g>
            <path
              d={`M${pA[0]},${pA[1]} Q${pC[0]},${pC[1]} ${pB[0]},${pB[1]}`}
              pathLength={1}
              strokeDasharray="1 1"
              strokeDashoffset={1 - routeP}
              fill="none"
              stroke={W.color.accent}
              strokeWidth={14}
              strokeLinecap="round"
            />
            <polygon points="32,0 -18,-20 -18,20" fill={W.color.accent} transform={`translate(${arrowTip[0]},${arrowTip[1]}) rotate(${arrowAng})`} />
          </g>
        ) : null}

        {vehPop > 0 && vehicleType !== "none" ? (
          <g transform={`translate(${vp[0]},${vp[1] + Math.sin(f * 1.1) * 3}) rotate(${vang}) scale(${1.15 * vehPop})`}>
            {vehicleType === "plane" ? (
              <g>
                <path d="M-55,0 Q-45,-9 40,-6 Q58,0 40,6 Q-45,9 -55,0 Z" fill="#1e1812" />
                <path d="M-5,-6 L-20,-62 L4,-62 L22,-6 Z M-5,6 L-20,62 L4,62 L22,6 Z" fill={W.color.accent} stroke="#1e1812" strokeWidth={3} />
              </g>
            ) : vehicleType === "ship" ? (
              <g>
                <path d="M-60,0 L60,0 L48,18 L-50,18 Z" fill="#1e1812" />
                <rect x={-26} y={-18} width={48} height={18} fill={W.color.accent} stroke="#1e1812" strokeWidth={3} />
              </g>
            ) : (
              <g>
                <rect x={-50} y={-20} width={86} height={30} rx={5} fill="#1e1812" />
                <polygon points="36,-8 52,10 36,10" fill={W.color.accent} />
                {[-32, -8, 16].map((wx) => <circle key={wx} cx={wx} cy={14} r={8} fill="#e8dec6" stroke="#1e1812" strokeWidth={3} />)}
              </g>
            )}
          </g>
        ) : null}

        {/* Origin & Destination pulse pins */}
        <g transform={`translate(${pA[0]},${pA[1]})`}>
          <circle r={18 * (1 + phOrig * 3)} fill="none" stroke={W.color.accent} strokeWidth={5} opacity={1 - phOrig} />
          <circle r={18} fill={W.color.accent} stroke="#14100c" strokeWidth={4} />
        </g>
        {s >= t0 + dur * 0.4 ? (
          <g transform={`translate(${pB[0]},${pB[1]})`}>
            <circle r={18 * (1 + phDest * 3)} fill="none" stroke={W.color.accent} strokeWidth={5} opacity={1 - phDest} />
            <circle r={18} fill={W.color.accent} stroke="#14100c" strokeWidth={4} />
          </g>
        ) : null}
      </svg>

      <TypeLabel text={String(orig.name || "ORIGIN").toUpperCase()} t={t0 + 0.25} cps={22} size={46} style={{ left: pA[0] - 90, top: pA[1] + 34 }} />
      <TypeLabel text={String(dest.name || "DEST").toUpperCase()} t={t0 + dur * 0.45} cps={22} size={46} accent style={{ left: pB[0] - 90, top: pB[1] + 34 }} />
    </div>
  );
};

// ============================================================================
// 12. EvidenceStringBoard (3 pinned real photos + animated sagging strings + climax stamp)
// ============================================================================
export const EvidenceStringBoard: React.FC<{ node: ModuleNode }> = ({ node }) => {
  const { s } = useSec();
  const { t0, t1, x, y, data } = node;
  const dur = Math.max(2.5, t1 - t0);
  const tMid = t0 + dur * 0.48;
  const tStamp = t0 + dur * 0.68;

  const pL: SceneAsset = data.photo_left || { src: "v5/p4.jpg", aspect: 1.333, caption: "EXHIBIT A" };
  const pC: SceneAsset = data.photo_center || { src: "v5/p6.jpg", aspect: 1.333, caption: "EXHIBIT B" };
  const pR: SceneAsset = data.photo_right || { src: "v5/p5.jpg", aspect: 1.333, caption: "EXHIBIT C" };

  const kL: K[] = [{ t: t0, x: x - 620, y: y - 40, s: 1, r: -4.2 }];
  const kC: K[] = [{ t: t0 + 0.3, x, y: y - 130, s: 1, r: -0.7 }];
  const kR: K[] = [{ t: t0 + 0.55, x: x + 620, y: y - 40, s: 1, r: 3.8 }];

  const pLBox = printBox(410, pL.aspect);
  const pRBox = printBox(410, pR.aspect);
  const pinL = pinAt(410, pL.aspect, kL, s);
  const pinR = pinAt(410, pR.aspect, kR, s);
  const anchor: [number, number] = [x, y + 140];

  return (
    <>
      <WPrint src={pC.src} aspect={pC.aspect} w={450} keys={kC} t0={t0 + 0.3} from={[0, -170, 5]} caption={pC.caption} />
      <WPrint src={pL.src} aspect={pL.aspect} w={410} keys={kL} t0={t0} from={[-280, 60, -10]} caption={pL.caption}>
        <TypeLabel text={String(data.left_label || pL.caption || "")} t={t0 + 0.35} cps={24} size={22} style={{ left: 6, top: pLBox.H + 14 }} />
      </WPrint>
      <WPrint src={pR.src} aspect={pR.aspect} w={410} keys={kR} t0={t0 + 0.55} from={[280, 60, 10]} caption={pR.caption}>
        <TypeLabel text={String(data.right_label || pR.caption || "")} t={t0 + 0.85} cps={24} size={22} style={{ left: 6, top: pRBox.H + 14 }} />
      </WPrint>

      <svg
        width={1800}
        height={1000}
        style={{ position: "absolute", left: x - 900, top: y - 500, overflow: "visible", pointerEvents: "none" }}
      >
        <StringLine a={[pinL[0] - (x - 900), pinL[1] - (y - 500)]} b={[anchor[0] - (x - 900), anchor[1] - (y - 500)]} t={tMid - 0.12} dur={0.45} sag={55} />
        <StringLine a={[pinR[0] - (x - 900), pinR[1] - (y - 500)]} b={[anchor[0] - (x - 900), anchor[1] - (y - 500)]} t={tMid + 0.14} dur={0.45} sag={55} />
      </svg>
      {s >= tMid - 0.2 ? <Pin x={anchor[0]} y={anchor[1]} /> : null}
      <Stamp text={String(data.verdict_stamp || "CASE CLOSED")} t={tStamp} x={x} y={y + 320} size={62} rot={-6} />
    </>
  );
};
