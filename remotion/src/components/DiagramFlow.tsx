import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { CardFrame, useTheme } from "../theme";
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
  const { fps } = useVideoConfig();

  const normNodes: DiagramNode[] = nodes.slice(0, 4).map((n, i) =>
    typeof n === "string" ? { id: `n${i}`, label: n } : n
  );

  const orderMap = new Map<string, number>();
  revealOrder.forEach((id, idx) => orderMap.set(id, idx));

  const count = Math.max(1, normNodes.length);
  const arrowP = interpolate(frame, [6, 26], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: theme.ease });

  return (
    <AbsoluteFill style={{ padding: theme.margin, justifyContent: "center" }}>
      {title && (
        <div style={{ fontSize: 56, fontWeight: 800, color: theme.colors.ink, marginBottom: 48 }}>
          <SmartText text={title} isDisplay />
        </div>
      )}

      <div
        style={{
          display: "grid",
          gridTemplateColumns: `repeat(${count}, minmax(0, 1fr))`,
          gap: 36,
          alignItems: "center",
          position: "relative",
        }}
      >
        {normNodes.map((node, i) => {
          const rank = orderMap.has(node.id) ? (orderMap.get(node.id) as number) : i;
          const sp = spring({ frame: Math.max(0, frame - rank * 5), fps, config: { damping: 13, stiffness: 210 } });
          const hasOutEdge = i < count - 1 || edges.some((e) => e.from === node.id);

          return (
            <div key={node.id} style={{ position: "relative", display: "flex", alignItems: "center" }}>
              <CardFrame
                accentBar={i === count - 1}
                style={{
                  flex: 1,
                  padding: "36px 32px",
                  minHeight: 280,
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "space-between",
                  gap: 20,
                  transform: `translateY(${interpolate(sp, [0, 1], [32, 0])}px) scale(${interpolate(sp, [0, 1], [0.9, 1])})`,
                  opacity: interpolate(sp, [0, 0.3], [0, 1], { extrapolateRight: "clamp" }),
                }}
              >
                <div
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 40,
                    fontWeight: 700,
                    color: i === count - 1 ? theme.colors.accent1 : theme.colors.accent2,
                  }}
                >
                  {String(i + 1).padStart(2, "0")}
                </div>
                <div style={{ fontSize: 44, fontWeight: 700, lineHeight: 1.22, color: theme.colors.ink }}>
                  <SmartText text={node.label} />
                </div>
                {node.subtitle && (
                  <div style={{ fontSize: 40, fontWeight: 500, color: theme.colors.muted, lineHeight: 1.25 }}>
                    <SmartText text={node.subtitle} />
                  </div>
                )}
              </CardFrame>

              {hasOutEdge && i < count - 1 && (
                <svg
                  width="36"
                  height="40"
                  viewBox="0 0 36 40"
                  style={{ position: "absolute", right: -36, opacity: arrowP, flexShrink: 0 }}
                >
                  <line x1="2" y1="20" x2="28" y2="20" stroke={theme.colors.accent1} strokeWidth={Math.max(3, theme.stroke)} />
                  <polyline points="20,10 30,20 20,30" fill="none" stroke={theme.colors.accent1} strokeWidth={Math.max(3, theme.stroke)} />
                </svg>
              )}
            </div>
          );
        })}
      </div>

      {edges.some((e) => e.label) && (
        <div style={{ marginTop: 32, display: "flex", gap: 24, flexWrap: "wrap" }}>
          {edges.filter((e) => e.label).map((e, idx) => (
            <div
              key={idx}
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 40,
                color: hexWithAlpha(theme.colors.ink, 0.85),
                backgroundColor: theme.colors.cardBg,
                border: `2px solid ${theme.colors.cardBorder}`,
                padding: "10px 22px",
                borderRadius: theme.radius,
              }}
            >
              {e.label}
            </div>
          ))}
        </div>
      )}
    </AbsoluteFill>
  );
};
