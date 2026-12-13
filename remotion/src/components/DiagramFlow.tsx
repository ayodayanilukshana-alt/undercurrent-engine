import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, SafeFrame, TYPE_SCALE, useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export interface DiagramNode {
  id: string;
  label: string;
  subtitle?: string;
}

export interface DiagramEdge {
  from: string;
  to: string;
  label?: string;
}

export interface DiagramFlowProps {
  title?: string;
  nodes?: (string | DiagramNode)[];
  edges?: DiagramEdge[];
  revealOrder?: string[];
}

export const DiagramFlow: React.FC<DiagramFlowProps> = ({
  title = "",
  nodes = [],
  edges = [],
  revealOrder = [],
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const normNodes: DiagramNode[] = nodes.slice(0, 4).map((n, i) =>
    typeof n === "string" ? { id: `n${i}`, label: n } : n
  );

  const orderMap = new Map<string, number>();
  revealOrder.forEach((id, idx) => orderMap.set(id, idx));

  const count = Math.max(1, normNodes.length);
  const titleSp = spring({ frame: Math.max(0, frame - 2), fps, config: { damping: 13, stiffness: 210 } });
  const stepFrames = Math.max(6, Math.round((durationInFrames * 0.45) / count));
  const pillSp = spring({ frame: Math.max(0, frame - Math.round(durationInFrames * 0.52)), fps, config: { damping: 14, stiffness: 200 } });

  return (
    <AbsoluteFill>
      <SafeFrame style={{ justifyContent: "center" }}>
        {title && (
          <div
            style={{
              fontSize: TYPE_SCALE.sectionTitle.fontSize,
              fontWeight: TYPE_SCALE.sectionTitle.fontWeight,
              lineHeight: TYPE_SCALE.sectionTitle.lineHeight,
              maxWidth: TYPE_SCALE.sectionTitle.maxWidth,
              textWrap: "balance",
              color: theme.colors.ink,
              marginBottom: 44,
              transform: `translateY(${interpolate(titleSp, [0, 1], [22, 0])}px)`,
              opacity: interpolate(titleSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            <SmartText text={title} isDisplay />
          </div>
        )}

        <div
          style={{
            display: "grid",
            gridTemplateColumns: `repeat(${count}, minmax(0, 1fr))`,
            gap: 44,
            alignItems: "center",
            position: "relative",
            width: "100%",
          }}
        >
          {normNodes.map((node, i) => {
            const rank = orderMap.has(node.id) ? (orderMap.get(node.id) as number) : i;
            const delay = Math.round(durationInFrames * 0.12) + rank * stepFrames;
            const sp = spring({ frame: Math.max(0, frame - delay), fps, config: { damping: 12, stiffness: 220 } });
            const arrowDash = 80;
            const arrowP = interpolate(frame, [delay + 6, delay + 18], [arrowDash, 0], {
              extrapolateLeft: "clamp",
              extrapolateRight: "clamp",
            });
            const hasOutEdge = i < count - 1 || edges.some((e) => e.from === node.id);

            return (
              <div key={node.id} style={{ position: "relative", display: "flex", alignItems: "center" }}>
                <CardFrame
                  accentBar={i === count - 1}
                  style={{
                    flex: 1,
                    padding: "36px 32px",
                    minHeight: 270,
                    display: "flex",
                    flexDirection: "column",
                    justifyContent: "space-between",
                    gap: 18,
                    transform: `translateY(${interpolate(sp, [0, 1], [34, 0])}px) scale(${interpolate(sp, [0, 1], [0.9, 1])})`,
                    opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
                  }}
                >
                  <div
                    style={{
                      fontFamily: theme.fonts.mono,
                      fontSize: TYPE_SCALE.eyebrow.fontSize,
                      fontWeight: TYPE_SCALE.eyebrow.fontWeight,
                      letterSpacing: TYPE_SCALE.eyebrow.letterSpacing,
                      textTransform: "uppercase",
                      color: i === count - 1 ? theme.colors.danger : theme.colors.accent2,
                    }}
                  >
                    STEP {String(i + 1).padStart(2, "0")}
                  </div>
                  <div style={{ fontSize: 40, fontWeight: 800, lineHeight: 1.18, color: theme.colors.cardInk }}>
                    <SmartText text={node.label} />
                  </div>
                  {node.subtitle && (
                    <div
                      style={{
                        fontSize: TYPE_SCALE.body.fontSize,
                        fontWeight: TYPE_SCALE.body.fontWeight,
                        lineHeight: TYPE_SCALE.body.lineHeight,
                        color: theme.colors.cardMuted,
                      }}
                    >
                      <SmartText text={node.subtitle} />
                    </div>
                  )}
                </CardFrame>

                {hasOutEdge && i < count - 1 && (
                  <svg
                    width="44"
                    height="44"
                    viewBox="0 0 44 44"
                    style={{ position: "absolute", right: -44, flexShrink: 0 }}
                  >
                    <line
                      x1="2"
                      y1="22"
                      x2="34"
                      y2="22"
                      stroke={theme.colors.accent1}
                      strokeWidth={Math.max(4, theme.stroke)}
                      strokeDasharray={arrowDash}
                      strokeDashoffset={arrowP}
                    />
                    <polyline
                      points="24,10 36,22 24,34"
                      fill="none"
                      stroke={theme.colors.accent1}
                      strokeWidth={Math.max(4, theme.stroke)}
                      opacity={arrowP < 30 ? 1 : 0}
                    />
                  </svg>
                )}
              </div>
            );
          })}
        </div>

        {edges.some((e) => e.label) && (
          <div
            style={{
              marginTop: 36,
              display: "flex",
              gap: 20,
              flexWrap: "wrap",
              transform: `translateY(${interpolate(pillSp, [0, 1], [18, 0])}px)`,
              opacity: interpolate(pillSp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
            }}
          >
            {edges.filter((e) => e.label).map((e, idx) => (
              <div
                key={idx}
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: TYPE_SCALE.caption.fontSize,
                  fontWeight: TYPE_SCALE.caption.fontWeight,
                  color: theme.colors.cardInk,
                  backgroundColor: theme.colors.cardSurface,
                  border: `2.5px solid ${hexWithAlpha(theme.colors.accent1, 0.55)}`,
                  padding: "10px 22px",
                  borderRadius: theme.radius,
                }}
              >
                {e.label}
              </div>
            ))}
          </div>
        )}
      </SafeFrame>
    </AbsoluteFill>
  );
};
