// UNDERCURRENT V7 — Styles 7..12 (Radically Distinct Native Visual Renderers)
// 7. comic_manga        8. map_timeline      9. ui_walkthrough
// 10. tactile_stopmotion 11. retention_memecut 12. cozy_lofi
// STRICT RULE: All hooks live at the top of every component before any conditional return.

import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile } from "remotion";
import { MapData, StyleTheme, V7Beat } from "../types";
import { RollNum, clamp, easeOut, hasSinhala, pickFont, safeImg, useBeatClock } from "../core";
import { StyleRenderProps } from "./styles_a";

// ============================================================================
// STYLE 7: COMIC / MANGA PANEL MOTION (Halftone + Speed Lines + Slanted Panels!)
// ============================================================================
export const ComicMangaRenderer: React.FC<StyleRenderProps> = ({ beat, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const p1 = spring({ frame: localFrame, fps, config: { damping: 11, stiffness: 250, mass: 0.6 } });
  const p2 = spring({ frame: Math.max(0, localFrame - 5), fps, config: { damping: 11, stiffness: 250, mass: 0.6 } });
  const zoom = interpolate(localS, [0, durS], [1.0, 1.12], clamp);
  const imgSrc = safeImg(beat.photo?.src);
  const img2 = safeImg(beat.photo2?.src);

  const rays = Array.from({ length: 28 }, (_, i) => {
    const a = (i / 28) * Math.PI * 2 + (localFrame % 4) * 0.04;
    return { x1: 960 + Math.cos(a) * 580, y1: 540 + Math.sin(a) * 420, x2: 960 + Math.cos(a) * 1250, y2: 540 + Math.sin(a) * 900 };
  });

  const starPts = Array.from({ length: 20 }, (_, i) => {
    const a = (i / 20) * Math.PI * 2;
    const r = i % 2 === 0 ? 145 : 88;
    return `${(160 + Math.cos(a) * r).toFixed(1)},${(160 + Math.sin(a) * r).toFixed(1)}`;
  }).join(" ");

  return (
    <AbsoluteFill style={{ background: "#fdf6e3", overflow: "hidden" }}>
      {/* Comic Book Halftone Dot Screen */}
      <AbsoluteFill
        style={{
          backgroundImage: `radial-gradient(rgba(${style.accentRgb},0.22) 2.5px, transparent 2.5px)`,
          backgroundSize: "18px 18px",
        }}
      />

      {/* Animated Manga Action Speed Lines */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {rays.map((r, i) => (
          <line key={i} x1={r.x1} y1={r.y1} x2={r.x2} y2={r.y2} stroke="#111111" strokeWidth={i % 3 === 0 ? 5 : 2} opacity={0.18} />
        ))}
      </svg>

      {/* Bold Comic Multi-Panel Grid */}
      <div style={{ position: "absolute", inset: "64px 76px", display: "flex", gap: 34 }}>
        {/* Left Hero Action Panel */}
        <div
          style={{
            flex: 1.25,
            background: "#ffffff",
            border: "10px solid #111111",
            boxShadow: "16px 16px 0px #111111",
            position: "relative",
            overflow: "hidden",
            transform: `skewX(-2deg) scale(${(0.92 + 0.08 * p1).toFixed(3)})`,
            opacity: p1,
          }}
        >
          {imgSrc ? (
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom.toFixed(4)})`, filter: "contrast(1.32) saturate(1.15)" }} />
          ) : (
            <div style={{ width: "100%", height: "100%", background: `linear-gradient(135deg, ${style.accent}, ${style.accent2})` }} />
          )}
          {/* Top Yellow Comic Narration Box */}
          <div style={{ position: "absolute", left: 26, top: 26, right: 90, background: "#fde047", border: "6px solid #111111", boxShadow: "8px 8px 0px #111111", padding: "14px 24px" }}>
            <div style={{ fontFamily: pickFont(beat.headline, "comic", language), fontSize: hasSinhala(beat.headline) ? 46 : 64, letterSpacing: hasSinhala(beat.headline) ? "0.02em" : "0.06em", color: "#111111", lineHeight: 1.05 }}>
              {beat.headline}
            </div>
          </div>
        </div>

        {/* Right Split Panels (Top Story Box + Bottom Close-Up / Stat) */}
        <div style={{ flex: 0.78, display: "flex", flexDirection: "column", gap: 30 }}>
          <div
            style={{
              flex: 1,
              background: "#ffffff",
              border: "10px solid #111111",
              boxShadow: "14px 14px 0px #111111",
              padding: "30px 34px",
              display: "flex",
              flexDirection: "column",
              justifyContent: "center",
              position: "relative",
              transform: `scale(${(0.9 + 0.1 * p2).toFixed(3)})`,
              opacity: p2,
            }}
          >
            <div style={{ background: style.accent, color: "#fff", alignSelf: "flex-start", fontFamily: pickFont(beat.badge || "PANEL", "comic", language), fontSize: 30, letterSpacing: "0.08em", padding: "4px 18px", border: "4px solid #111111", marginBottom: 18 }}>
              {beat.badge || "BREAKING PANEL!"}
            </div>
            <div style={{ fontFamily: pickFont(beat.subtext, "hand", language), fontSize: hasSinhala(beat.subtext) ? 34 : 40, fontWeight: 700, color: "#111111", lineHeight: 1.3 }}>
              {beat.subtext}
            </div>
          </div>

          <div
            style={{
              flex: 0.9,
              background: style.accent2,
              border: "10px solid #111111",
              boxShadow: "14px 14px 0px #111111",
              position: "relative",
              overflow: "hidden",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              opacity: p2,
            }}
          >
            {img2 ? (
              <Img src={img2} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.35)" }} />
            ) : (
              <div style={{ textAlign: "center", padding: 24 }}>
                <div style={{ fontFamily: pickFont(beat.metric_unit || "IMPACT", "comic", language), fontSize: 96, color: "#111111", lineHeight: 1.0 }}>
                  {beat.metric_to !== undefined ? (
                    <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.75} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
                  ) : (
                    beat.highlight_phrase || "SHOCK!"
                  )}
                </div>
                {beat.metric_unit ? (
                  <div style={{ fontFamily: pickFont(beat.metric_unit, "comic", language), fontSize: 36, color: "#111111", marginTop: 8 }}>{beat.metric_unit}</div>
                ) : null}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Comic Jagged Starburst Impact Badge */}
      <svg width={320} height={320} style={{ position: "absolute", left: 970, top: 64, transform: `rotate(-10deg) scale(${(0.7 + 0.3 * p2).toFixed(3)})`, opacity: p2, pointerEvents: "none" }}>
        <polygon points={starPts} fill={style.accent} stroke="#111111" strokeWidth={8} />
        <text x={160} y={172} textAnchor="middle" fontFamily={pickFont("POW!", "comic", language)} fontSize={52} fill="#fde047" stroke="#111111" strokeWidth={3}>
          {beat.role === "verdict" ? "BOOM!" : beat.role === "stat_shock" ? "WHOA!" : "FACT!"}
        </text>
      </svg>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 8: MAP & TIMELINE VISUAL EXPLAINER (Full-Screen GeoJSON + Scrubber Bar!)
// ============================================================================
const mapProj = (m: MapData, lon: number, lat: number): [number, number] => [
  Math.max(140, Math.min(m.w - 140, (lon - m.proj.lon0) * m.proj.c * m.proj.k)),
  Math.max(140, Math.min(m.h - 140, (m.proj.latTop - lat) * m.proj.k)),
];

export const MapTimelineRenderer: React.FC<StyleRenderProps> = ({ beat, beatIndex, totalBeats, style, language, mapData }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const pop = spring({ frame: localFrame, fps, config: { damping: 14, stiffness: 200, mass: 0.7 } });
  const routeP = interpolate(localS, [0.1, Math.max(0.45, durS * 0.78)], [0, 1], { ...clamp, easing: easeOut });
  const zoom = interpolate(localS, [0, durS], [1.0, 1.09], clamp);

  const orig = beat.map_origin || { name: "ORIGIN", lon: 2.35, lat: 48.86 };
  const dest = beat.map_dest || { name: "TARGET", lon: 16.37, lat: 48.21 };
  const pA = mapProj(mapData, Number(orig.lon), Number(orig.lat));
  const pB = mapProj(mapData, Number(dest.lon), Number(dest.lat));
  const pC: [number, number] = [(pA[0] + pB[0]) / 2, Math.min(pA[1], pB[1]) - 220];
  const q = (u: number): [number, number] => [
    (1 - u) ** 2 * pA[0] + 2 * (1 - u) * u * pC[0] + u * u * pB[0],
    (1 - u) ** 2 * pA[1] + 2 * (1 - u) * u * pC[1] + u * u * pB[1],
  ];
  const tip = q(routeP);
  const prev = q(Math.max(0, routeP - 0.02));
  const ang = (Math.atan2(tip[1] - prev[1], tip[0] - prev[0]) * 180) / Math.PI;
  const focus = beat.focus_keys || [];
  const imgSrc = safeImg(beat.photo?.src);
  const tlPct = ((beatIndex + routeP) / Math.max(1, totalBeats)) * 100;

  return (
    <AbsoluteFill style={{ background: style.bg, overflow: "hidden" }}>
      {/* Full-Screen Living Cartography Canvas */}
      <svg viewBox={`0 0 ${mapData.w} ${mapData.h}`} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", transform: `scale(${zoom.toFixed(4)})` }}>
        {/* Lat/Lon Tactical Grid */}
        {Array.from({ length: 12 }, (_, i) => (
          <line key={`v${i}`} x1={i * 320} y1={0} x2={i * 320} y2={mapData.h} stroke="rgba(120,210,245,0.10)" strokeWidth={3} />
        ))}
        {Array.from({ length: 7 }, (_, i) => (
          <line key={`h${i}`} x1={0} y1={i * 320} x2={mapData.w} y2={i * 320} stroke="rgba(120,210,245,0.10)" strokeWidth={3} />
        ))}
        {Object.entries(mapData.shapes || {}).map(([name, d]) => {
          const hit = focus.includes(name);
          return (
            <path
              key={name}
              d={d}
              fillRule="evenodd"
              fill={hit ? `rgba(${style.accentRgb},0.52)` : "rgba(70,115,142,0.42)"}
              stroke={hit ? style.accent : "rgba(180,226,248,0.45)"}
              strokeWidth={hit ? 9 : 3}
            />
          );
        })}
        <path d={`M${pA[0]},${pA[1]} Q${pC[0]},${pC[1]} ${pB[0]},${pB[1]}`} fill="none" stroke={style.accent} strokeWidth={18} strokeDasharray="36 22" pathLength={1} strokeDashoffset={1 - routeP} />
        <polygon points="52,0 -30,-32 -30,32" fill={style.accent2} transform={`translate(${tip[0]},${tip[1]}) rotate(${ang})`} />
        <circle cx={pA[0]} cy={pA[1]} r={26} fill={style.accent} stroke="#fff" strokeWidth={7} />
        <circle cx={pB[0]} cy={pB[1]} r={26} fill={style.accent2} stroke="#fff" strokeWidth={7} />
        <text x={pA[0]} y={pA[1] - 48} textAnchor="middle" fontFamily={pickFont(orig.name, "mono", language)} fontWeight={700} fontSize={78} fill="#ffffff">
          {orig.name.toUpperCase()}
        </text>
        <text x={pB[0]} y={pB[1] - 48} textAnchor="middle" fontFamily={pickFont(dest.name, "mono", language)} fontWeight={700} fontSize={78} fill={style.accent2}>
          {dest.name.toUpperCase()}
        </text>
      </svg>

      {/* Top-Left Floating Intelligence Card */}
      <div style={{ position: "absolute", left: 72, top: 64, width: 780, background: "rgba(8, 20, 30, 0.88)", border: `3px solid ${style.accent}`, padding: "28px 36px", opacity: pop }}>
        <div style={{ fontFamily: pickFont(beat.badge || "ATLAS", "mono", language), fontSize: 22, fontWeight: 700, color: style.accent2, letterSpacing: "0.14em" }}>
          {beat.badge || "GEOPOLITICAL BRIEF"}
        </div>
        <div style={{ fontFamily: pickFont(beat.headline, "display", language), fontSize: hasSinhala(beat.headline) ? 50 : 62, fontWeight: 700, color: "#ffffff", lineHeight: 1.06, marginTop: 8 }}>
          {beat.headline}
        </div>
        <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 26, color: "#cfe6f2", marginTop: 12, lineHeight: 1.38 }}>
          {beat.subtext}
        </div>
      </div>

      {/* Top-Right Archival Location Photo Inset */}
      {imgSrc ? (
        <div style={{ position: "absolute", right: 72, top: 64, width: 460, height: 310, border: `4px solid ${style.accent2}`, boxShadow: "0 20px 50px rgba(0,0,0,0.75)", overflow: "hidden", opacity: pop }}>
          <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
      ) : null}

      {/* Bottom Live Historical Timeline Scrubber Rail */}
      <div style={{ position: "absolute", left: 72, right: 72, bottom: 52, height: 96, background: "rgba(6, 16, 24, 0.92)", border: "2px solid rgba(120,210,245,0.35)", padding: "18px 34px", boxSizing: "border-box", display: "flex", flexDirection: "column", justifyContent: "center" }}>
        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: pickFont("TIMELINE", "mono", language), fontSize: 20, fontWeight: 700, color: style.accent2, marginBottom: 12 }}>
          <span>TIMELINE · BEAT {beatIndex + 1} / {totalBeats}</span>
          <span>{beat.metric_to !== undefined ? `${beat.metric_prefix || ""}${beat.metric_to}${beat.metric_suffix || ""} ${beat.metric_unit || ""}` : `${orig.name} → ${dest.name}`}</span>
        </div>
        <div style={{ height: 14, width: "100%", background: "rgba(255,255,255,0.14)", borderRadius: 7, overflow: "hidden" }}>
          <div style={{ height: "100%", width: `${Math.min(100, tlPct).toFixed(1)}%`, background: `linear-gradient(90deg, ${style.accent2}, ${style.accent})` }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 9: SCREEN RECORDING / INTERACTIVE UI WALKTHROUGH (Browser + Live Cursor!)
// ============================================================================
export const UIWalkthroughRenderer: React.FC<StyleRenderProps> = ({ beat, beatIndex, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const pop = spring({ frame: localFrame, fps, config: { damping: 15, stiffness: 210, mass: 0.7 } });
  const cursorP = interpolate(localS, [0.15, Math.min(1.2, durS * 0.65)], [0, 1], { ...clamp, easing: easeOut });
  const clickRipple = interpolate(localS, [Math.min(1.2, durS * 0.65), Math.min(1.65, durS * 0.85)], [0, 1], clamp);
  const imgSrc = safeImg(beat.photo?.src);

  const curX = interpolate(cursorP, [0, 1], [380, 1180], clamp);
  const curY = interpolate(cursorP, [0, 1], [760, 440], clamp);
  const items = beat.items && beat.items.length > 0 ? beat.items.slice(0, 4) : [
    { label: "Metric A", value: 42, display: "42.0" },
    { label: "Metric B", value: 89, display: "89.4", highlight: true },
  ];
  const maxV = Math.max(1, ...items.map((it) => Number(it.value) || 1));

  return (
    <AbsoluteFill style={{ background: `linear-gradient(145deg, ${style.bg} 0%, ${style.bg2} 100%)`, padding: "58px 86px", boxSizing: "border-box" }}>
      {/* Realistic Desktop / Browser App Window Chrome */}
      <div style={{ width: "100%", height: "100%", background: "#0f172a", borderRadius: 24, border: "2px solid rgba(148,163,184,0.32)", boxShadow: "0 40px 100px rgba(0,0,0,0.75)", overflow: "hidden", display: "flex", flexDirection: "column", opacity: pop }}>
        {/* macOS Title Bar + URL Bar */}
        <div style={{ height: 68, background: "#1e293b", borderBottom: "1px solid rgba(148,163,184,0.22)", display: "flex", alignItems: "center", padding: "0 28px", gap: 14 }}>
          <div style={{ width: 18, height: 18, borderRadius: "50%", background: "#ef4444" }} />
          <div style={{ width: 18, height: 18, borderRadius: "50%", background: "#f59e0b" }} />
          <div style={{ width: 18, height: 18, borderRadius: "50%", background: "#22c55e" }} />
          <div style={{ marginLeft: 28, flex: 1, height: 40, borderRadius: 10, background: "#0f172a", border: "1px solid rgba(148,163,184,0.25)", display: "flex", alignItems: "center", padding: "0 20px", fontFamily: pickFont("https://", "mono", language), fontSize: 20, color: "#94a3b8" }}>
            🔒 analytics.studio/report/step-{beatIndex + 1} · {beat.badge || "LIVE INSPECTOR"}
          </div>
          <div style={{ background: style.accent, color: "#fff", fontFamily: pickFont("LIVE", "mono", language), fontWeight: 700, fontSize: 18, padding: "8px 18px", borderRadius: 8 }}>
            ● LIVE AUDIT
          </div>
        </div>

        {/* App Body: Left Sidebar + Interactive Main Dashboard */}
        <div style={{ flex: 1, display: "flex" }}>
          <div style={{ width: 310, background: "#111c33", borderRight: "1px solid rgba(148,163,184,0.18)", padding: 28, display: "flex", flexDirection: "column", gap: 16 }}>
            {["Overview", "Live Data", "Deep Audit", "Comparison", "Sources"].map((tab, ti) => {
              const active = ti === (beatIndex % 5);
              return (
                <div key={tab} style={{ padding: "14px 18px", borderRadius: 12, background: active ? `rgba(${style.accentRgb},0.22)` : "transparent", border: active ? `2px solid ${style.accent}` : "2px solid transparent", fontFamily: pickFont(tab, "mono", language), fontSize: 22, fontWeight: 700, color: active ? "#ffffff" : "#94a3b8" }}>
                  {active ? "▸ " : "  "}{tab}
                </div>
              );
            })}
            <div style={{ marginTop: "auto", background: "#0b1220", borderRadius: 14, padding: 18, fontFamily: pickFont("LOG", "mono", language), fontSize: 17, color: "#38bdf8", lineHeight: 1.5 }}>
              $ status: verified<br />
              $ frame: {localFrame}<br />
              $ signal: active
            </div>
          </div>

          <div style={{ flex: 1, padding: "42px 52px", display: "flex", flexDirection: "column", gap: 26, position: "relative" }}>
            <div style={{ fontFamily: pickFont(beat.headline, "display", language), fontSize: hasSinhala(beat.headline) ? 54 : 64, fontWeight: 700, color: "#f8fafc", lineHeight: 1.08 }}>
              {beat.headline}
            </div>
            <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 28, color: "#cbd5e1", lineHeight: 1.4 }}>
              {beat.subtext}
            </div>

            {/* Interactive Highlight Panel */}
            <div style={{ flex: 1, display: "flex", gap: 32 }}>
              <div style={{ flex: 1.1, background: "#1e293b", borderRadius: 18, border: `2px solid ${clickRipple > 0.05 ? style.accent : "rgba(148,163,184,0.22)"}`, padding: 32, display: "flex", flexDirection: "column", justifyContent: "center", gap: 22 }}>
                {beat.metric_to !== undefined ? (
                  <>
                    <div style={{ fontFamily: pickFont("KPI", "mono", language), fontSize: 22, color: "#94a3b8" }}>MEASURED VALUE</div>
                    <div style={{ fontFamily: pickFont(beat.metric_unit || "", "display", language), fontSize: 112, fontWeight: 700, color: style.accent2, lineHeight: 1.0 }}>
                      <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.85} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} />
                    </div>
                    <div style={{ fontFamily: pickFont(beat.metric_unit || "", "mono", language), fontSize: 26, color: "#f8fafc" }}>{beat.metric_unit || ""}</div>
                  </>
                ) : (
                  items.map((it, idx) => {
                    const bp = interpolate(localS, [0.15 + idx * 0.14, 0.75 + idx * 0.14], [0, 1], { ...clamp, easing: easeOut });
                    return (
                      <div key={idx}>
                        <div style={{ display: "flex", justifyContent: "space-between", fontFamily: pickFont(it.label, "mono", language), fontSize: 22, color: "#e2e8f0", marginBottom: 8 }}>
                          <span>{it.label}</span>
                          <span style={{ color: it.highlight ? style.accent2 : "#38bdf8" }}>{it.display || String(it.value)}</span>
                        </div>
                        <div style={{ height: 26, borderRadius: 8, background: "#0f172a", overflow: "hidden" }}>
                          <div style={{ height: "100%", width: `${(Math.max(10, (it.value / maxV) * 100) * bp).toFixed(1)}%`, background: it.highlight ? style.accent : style.accent2 }} />
                        </div>
                      </div>
                    );
                  })
                )}
              </div>

              {imgSrc ? (
                <div style={{ flex: 0.9, borderRadius: 18, overflow: "hidden", border: "2px solid rgba(148,163,184,0.28)" }}>
                  <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
                </div>
              ) : null}
            </div>
          </div>
        </div>
      </div>

      {/* Animated Mouse Cursor + Click Ripple Ring */}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        {clickRipple > 0.02 && clickRipple < 0.98 ? (
          <circle cx={curX} cy={curY} r={14 + clickRipple * 48} fill="none" stroke={style.accent2} strokeWidth={4} opacity={1 - clickRipple} />
        ) : null}
        <g transform={`translate(${curX.toFixed(1)}, ${curY.toFixed(1)})`}>
          <polygon points="0,0 0,44 13,34 22,52 31,47 22,30 37,28" fill="#ffffff" stroke="#0f172a" strokeWidth={4} strokeLinejoin="round" />
        </g>
      </svg>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 10: STOP-MOTION / TACTILE CRAFT LOOK (Stepped 8fps Paper Cutouts!)
// ============================================================================
export const TactileStopMotionRenderer: React.FC<StyleRenderProps> = ({ beat, beatIndex, style, language }) => {
  // STEPPED 8FPS STOP-MOTION CHOPPINESS (stepFrames = 3 at 24fps)!
  const { localFrame, fps, localS } = useBeatClock(beat, 3);
  const pop = spring({ frame: localFrame, fps, config: { damping: 12, stiffness: 200, mass: 0.8 } });
  const jitterRot = Math.sin(localFrame * 1.9) * 1.6;
  const imgSrc = safeImg(beat.photo?.src);

  return (
    <AbsoluteFill style={{ background: style.bg, overflow: "hidden" }}>
      {/* Tactile Kraft Paper / Cork Craft Board Texture */}
      <Img src={staticFile("v7/paper.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", opacity: 0.72, mixBlendMode: "multiply" }} />

      {/* Torn Paper Cutout Background Strip */}
      <div
        style={{
          position: "absolute",
          left: 80,
          right: 80,
          top: 76,
          bottom: 76,
          background: "#f7efe1",
          clipPath: "polygon(1% 2%, 98% 0%, 100% 97%, 2% 99%, 0% 48%)",
          boxShadow: "0 24px 54px rgba(0,0,0,0.45)",
          transform: `rotate(${(jitterRot * 0.35).toFixed(2)}deg)`,
        }}
      />

      {/* Masking Tape Strips Holding Paper Cutout */}
      <div style={{ position: "absolute", left: 160, top: 54, width: 190, height: 48, background: style.accent2, opacity: 0.85, transform: "rotate(-11deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.25)" }} />
      <div style={{ position: "absolute", right: 170, top: 58, width: 190, height: 48, background: style.accent, opacity: 0.85, transform: "rotate(9deg)", boxShadow: "0 4px 10px rgba(0,0,0,0.25)" }} />

      <div style={{ position: "absolute", inset: "130px 150px", display: "flex", gap: 56, alignItems: "center" }}>
        {/* Left: Tactile Polaroid / Paper-Cut Photograph with Push-Pin */}
        <div
          style={{
            flex: 0.95,
            height: 700,
            background: "#ffffff",
            padding: "26px 26px 76px",
            boxSizing: "border-box",
            boxShadow: "14px 20px 36px rgba(0,0,0,0.38)",
            transform: `rotate(${(-3.2 + jitterRot + (1 - pop) * 14).toFixed(2)}deg) scale(${(0.9 + 0.1 * pop).toFixed(3)})`,
            position: "relative",
          }}
        >
          {/* Red Push-Pin */}
          <div style={{ position: "absolute", left: "50%", top: -12, width: 28, height: 28, borderRadius: "50%", transform: "translateX(-50%)", background: `radial-gradient(circle at 35% 35%, #ff9b9b, ${style.accent} 60%, #4a0a0a)`, boxShadow: "3px 6px 8px rgba(0,0,0,0.45)" }} />
          {imgSrc ? (
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.08) sepia(0.18)" }} />
          ) : (
            <div style={{ width: "100%", height: "100%", background: style.accent2, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: pickFont("CRAFT", "hand", language), fontSize: 120, color: "#1d1914", fontWeight: 700 }}>
              #{beatIndex + 1}
            </div>
          )}
          <div style={{ position: "absolute", left: 26, right: 26, bottom: 20, fontFamily: pickFont(beat.badge || "EXHIBIT", "mono", language), fontWeight: 700, fontSize: 22, color: "#3d3328", textAlign: "center" }}>
            {beat.badge || `CRAFT CUT #${beatIndex + 1}`}
          </div>
        </div>

        {/* Right: Cutout Construction-Paper Title & Note */}
        <div style={{ flex: 1.05, display: "flex", flexDirection: "column", gap: 26, transform: `rotate(${(1.4 - jitterRot * 0.6).toFixed(2)}deg)` }}>
          <div style={{ background: style.accent, color: "#fffdf7", padding: "18px 30px", boxShadow: "10px 12px 0px rgba(30,22,14,0.28)", clipPath: "polygon(0% 4%, 99% 0%, 100% 96%, 1% 100%)" }}>
            <div style={{ fontFamily: pickFont(beat.headline, "display", language), fontSize: hasSinhala(beat.headline) ? 54 : 72, fontWeight: 700, lineHeight: 1.06 }}>
              {beat.headline}
            </div>
          </div>

          <div style={{ background: "#fff8d6", padding: "32px 38px", border: "3px dashed #78664e", boxShadow: "8px 10px 24px rgba(0,0,0,0.22)", fontFamily: pickFont(beat.subtext, "hand", language), fontSize: 38, lineHeight: 1.38, color: "#261e16", fontWeight: 700 }}>
            {beat.subtext}
          </div>

          {beat.metric_to !== undefined ? (
            <div style={{ alignSelf: "flex-start", background: "#1e1a16", color: style.accent2, padding: "14px 32px", fontFamily: pickFont(beat.metric_unit || "", "mono", language), fontSize: 54, fontWeight: 700, boxShadow: "8px 8px 0px rgba(0,0,0,0.25)" }}>
              <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.85} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} /> {beat.metric_unit || ""}
            </div>
          ) : null}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 11: FAST-PACED RETENTION / MEME-CUT EDIT (Bounce Outlined Captions + Progress Bar!)
// ============================================================================
export const RetentionMemeCutRenderer: React.FC<StyleRenderProps> = ({ beat, beatIndex, totalBeats, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const punch = spring({ frame: localFrame, fps, config: { damping: 10, stiffness: 320, mass: 0.5 } });
  const zoom = interpolate(localS, [0, durS], [1.04, 1.18], clamp);
  const imgSrc = safeImg(beat.photo?.src);

  const progPct = ((beatIndex + interpolate(localS, [0, durS], [0, 1], clamp)) / Math.max(1, totalBeats)) * 100;
  const words = (beat.caption || beat.headline).split(/\s+/).filter(Boolean).slice(0, 10);
  const activeIdx = Math.min(words.length - 1, Math.floor(interpolate(localS, [0, durS], [0, words.length], clamp)));

  return (
    <AbsoluteFill style={{ background: "#09090b", overflow: "hidden" }}>
      {/* High-Energy Zooming Visual Background */}
      {imgSrc ? (
        <AbsoluteFill>
          <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${zoom.toFixed(4)})`, filter: "contrast(1.22) saturate(1.25) brightness(0.62)" }} />
        </AbsoluteFill>
      ) : (
        <AbsoluteFill style={{ background: `radial-gradient(circle at 50% 50%, ${style.bg2}, #09090b)` }} />
      )}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 75% at 50% 50%, rgba(0,0,0,0.18), rgba(0,0,0,0.78))" }} />

      {/* Top Vibrant Retention Progress Bar */}
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: 18, background: "rgba(255,255,255,0.16)" }}>
        <div style={{ height: "100%", width: `${Math.min(100, progPct).toFixed(1)}%`, background: `linear-gradient(90deg, #facc15, ${style.accent}, #38bdf8)` }} />
      </div>

      {/* Top-Left Punchy Reaction Sticker */}
      <div
        style={{
          position: "absolute",
          left: 72,
          top: 56,
          background: "#facc15",
          color: "#09090b",
          border: "6px solid #09090b",
          borderRadius: 18,
          padding: "10px 26px",
          fontFamily: pickFont(beat.badge || "FACT", "display", language),
          fontSize: 34,
          fontWeight: 700,
          transform: `rotate(-4deg) scale(${punch.toFixed(3)})`,
          boxShadow: "8px 8px 0px #09090b",
        }}
      >
        ⚡ {beat.badge || `#${beatIndex + 1} INSANE FACT`}
      </div>

      {/* Center Giant Stat OR Punch Headline */}
      <div style={{ position: "absolute", left: 100, right: 100, top: 210, textAlign: "center", transform: `scale(${(0.86 + 0.14 * punch).toFixed(3)})` }}>
        {beat.metric_to !== undefined ? (
          <div style={{ fontFamily: pickFont(beat.metric_unit || "", "display", language), fontSize: 188, fontWeight: 700, color: "#4ade80", WebkitTextStroke: "6px #09090b", textShadow: "0 14px 30px rgba(0,0,0,0.85)", lineHeight: 0.98 }}>
            <RollNum from={beat.metric_from ?? 0} to={beat.metric_to} localS={localS} dur={0.65} prefix={beat.metric_prefix || ""} suffix={beat.metric_suffix || ""} /> {beat.metric_unit || ""}
          </div>
        ) : (
          <div style={{ fontFamily: pickFont(beat.headline, "display", language), fontSize: hasSinhala(beat.headline) ? 74 : 108, fontWeight: 700, color: "#ffffff", WebkitTextStroke: "4px #09090b", textShadow: "0 12px 28px rgba(0,0,0,0.9)", lineHeight: 1.04, textTransform: hasSinhala(beat.headline) ? "none" : "uppercase" }}>
            {beat.headline}
          </div>
        )}
      </div>

      {/* Bottom Viral Word-Pop Outlined Retention Captions */}
      <div style={{ position: "absolute", left: 110, right: 110, bottom: 110, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "10px 18px" }}>
        {words.map((w, wi) => {
          const isHot = wi === activeIdx;
          return (
            <span
              key={wi}
              style={{
                fontFamily: pickFont(w, "display", language),
                fontSize: hasSinhala(w) ? 54 : 68,
                fontWeight: 700,
                color: isHot ? "#facc15" : "#ffffff",
                background: isHot ? style.accent : "rgba(9,9,11,0.72)",
                padding: "4px 18px",
                borderRadius: 12,
                border: "4px solid #09090b",
                transform: `scale(${isHot ? 1.14 : 1.0})`,
                textShadow: "0 4px 12px rgba(0,0,0,0.85)",
              }}
            >
              {w}
            </span>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ============================================================================
// STYLE 12: COZY LO-FI / AMBIENT VISUAL LOOP (Twilight Window + Steaming Mug + Lamp!)
// ============================================================================
export const CozyLofiRenderer: React.FC<StyleRenderProps> = ({ beat, beatIndex, style, language }) => {
  const { localFrame, fps, localS, durS } = useBeatClock(beat);
  const fade = spring({ frame: localFrame, fps, config: { damping: 18, stiffness: 110, mass: 1.0 } });
  const cloudX = interpolate(localS, [0, durS], [0, 48], clamp);
  const steamPhase = localS * 2.2;
  const imgSrc = safeImg(beat.photo?.src);

  return (
    <AbsoluteFill style={{ background: "linear-gradient(155deg, #1b1726 0%, #2a2038 52%, #1d1624 100%)", overflow: "hidden" }}>
      {/* Warm Desk Lamp Ambient Glow */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 52% 58% at 30% 62%, rgba(251,191,36,0.22) 0%, transparent 72%)" }} />

      {/* LEFT SIDE: Cozy Illustrated Lo-Fi Study Window + Desk + Steaming Coffee Mug */}
      <svg width={880} height={1080} viewBox="0 0 880 1080" style={{ position: "absolute", left: 0, top: 0 }}>
        {/* Twilight Window Frame */}
        <rect x={80} y={96} width={660} height={540} rx={20} fill="#141830" stroke="#3b2f4a" strokeWidth={18} />
        {/* Crescent Moon & Stars */}
        <circle cx={600} cy={210} r={44} fill="#fef3c7" />
        <circle cx={618} cy={200} r={38} fill="#141830" />
        {[[180, 180], [290, 240], [420, 175], [510, 260], [220, 310]].map(([sx, sy], i) => (
          <circle key={i} cx={sx} cy={sy} r={3.5 + (i % 2)} fill="#fde68a" opacity={0.55 + 0.4 * Math.sin(localS * 2.5 + i)} />
        ))}
        {/* Soft Drifting Night Clouds */}
        <g transform={`translate(${(140 + cloudX).toFixed(1)}, 370)`} opacity={0.35}>
          <ellipse cx={90} cy={30} rx={110} ry={34} fill="#a78bfa" />
          <ellipse cx={180} cy={20} rx={90} ry={40} fill="#c4b5fd" />
        </g>
        {/* Distant City Skyline Silhouette */}
        <rect x={95} y={485} width={630} height={140} fill="#0f1224" />
        {[130, 200, 285, 370, 460, 550, 625].map((bx, i) => (
          <rect key={i} x={bx} y={410 + (i % 3) * 32} width={54} height={215 - (i % 3) * 32} fill="#181c36" />
        ))}
        {/* Window Cross Bars */}
        <line x1={410} y1={96} x2={410} y2={636} stroke="#3b2f4a" strokeWidth={14} />
        <line x1={80} y1={366} x2={740} y2={366} stroke="#3b2f4a" strokeWidth={14} />

        {/* Wooden Study Desk Surface */}
        <rect x={0} y={760} width={880} height={320} fill="#3d2b22" />
        <rect x={0} y={760} width={880} height={18} fill="#5c4132" />

        {/* Warm Glowing Desk Lamp */}
        <rect x={145} y={736} width={110} height={24} rx={8} fill="#d97706" />
        <line x1={200} y1={736} x2={220} y2={580} stroke="#b45309" strokeWidth={12} strokeLinecap="round" />
        <polygon points="155,595 295,595 265,530 185,530" fill="#f59e0b" />
        <polygon points="155,595 295,595 360,760 90,760" fill="rgba(253,224,71,0.14)" />

        {/* Animated Steaming Coffee Mug */}
        <g transform="translate(520, 680)">
          <path d={`M 28 ${(-16 - (steamPhase * 12) % 32).toFixed(1)} Q 16 -46 34 -74`} fill="none" stroke="rgba(255,245,235,0.48)" strokeWidth={5} strokeLinecap="round" />
          <path d={`M 56 ${(-22 - ((steamPhase + 1.2) * 12) % 32).toFixed(1)} Q 68 -52 50 -82`} fill="none" stroke="rgba(255,245,235,0.42)" strokeWidth={5} strokeLinecap="round" />
          <rect x={0} y={0} width={86} height={82} rx={14} fill="#f5e6d3" />
          <path d="M 86 18 C 118 18 118 62 86 62" fill="none" stroke="#f5e6d3" strokeWidth={12} />
        </g>
      </svg>

      {/* RIGHT SIDE: Calm Floating Editorial Study Journal Card */}
      <div
        style={{
          position: "absolute",
          left: 860,
          right: 92,
          top: 96,
          bottom: 96,
          background: "rgba(32, 26, 44, 0.86)",
          border: `2px solid rgba(${style.accentRgb},0.42)`,
          borderRadius: 32,
          boxShadow: "0 30px 80px rgba(0,0,0,0.55)",
          padding: "46px 54px",
          boxSizing: "border-box",
          display: "flex",
          flexDirection: "column",
          gap: 24,
          opacity: fade,
        }}
      >
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontFamily: pickFont(beat.badge || "NOTE", "mono", language), fontSize: 22, color: style.accent, letterSpacing: "0.14em" }}>
            ☾ {beat.badge || `CHAPTER NOTE 0${beatIndex + 1}`}
          </span>
          <span style={{ fontFamily: pickFont("LOFI", "mono", language), fontSize: 19, color: "#a78bfa" }}>
            ambient · calm
          </span>
        </div>

        <div style={{ fontFamily: pickFont(beat.headline, "serif", language), fontSize: hasSinhala(beat.headline) ? 50 : 58, fontWeight: 700, color: "#fef3c7", lineHeight: 1.18 }}>
          {beat.headline}
        </div>

        {imgSrc ? (
          <div style={{ flex: 1, borderRadius: 20, overflow: "hidden", border: "2px solid rgba(254,243,199,0.22)" }}>
            <Img src={imgSrc} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "sepia(0.22) brightness(0.88) contrast(0.96)" }} />
          </div>
        ) : null}

        <div style={{ fontFamily: pickFont(beat.subtext, "serif", language), fontSize: 30, lineHeight: 1.52, color: "#e9d5ff" }}>
          {beat.subtext}
        </div>
      </div>
    </AbsoluteFill>
  );
};
