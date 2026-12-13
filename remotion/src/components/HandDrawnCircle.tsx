import React from "react";
import { interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import { useTheme } from "../theme";

export interface HandDrawnCircleProps {
  children: React.ReactNode;
  delayFrac?: number;
  color?: string;
}

/**
 * Reusable hand-drawn red marker oval that cleanly hugs the outer rim of any text or numeral
 * without ever slicing through characters.
 */
export const HandDrawnCircle: React.FC<HandDrawnCircleProps> = ({
  children,
  delayFrac = 0.42,
  color,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  const startF = Math.round(durationInFrames * delayFrac);
  const endF = Math.max(startF + 12, Math.round(durationInFrames * Math.min(0.88, delayFrac + 0.28)));
  const draw = interpolate(frame, [startF, endF], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const strokeColor = color || theme.colors.danger;
  const dashLen = 680;

  return (
    <span
      style={{
        position: "relative",
        display: "inline-block",
        padding: "6px 18px",
        whiteSpace: "nowrap",
      }}
    >
      <span style={{ position: "relative", zIndex: 2 }}>{children}</span>
      <svg
        viewBox="0 0 220 100"
        preserveAspectRatio="none"
        style={{
          position: "absolute",
          left: "-18px",
          right: "-18px",
          top: "-14px",
          bottom: "-14px",
          width: "calc(100% + 36px)",
          height: "calc(100% + 28px)",
          overflow: "visible",
          pointerEvents: "none",
          zIndex: 3,
        }}
      >
        <ellipse
          cx="110"
          cy="50"
          rx="102"
          ry="42"
          fill="none"
          stroke={strokeColor}
          strokeWidth="6"
          strokeLinecap="round"
          vectorEffect="non-scaling-stroke"
          strokeDasharray={dashLen}
          strokeDashoffset={dashLen * (1 - draw)}
        />
      </svg>
    </span>
  );
};
