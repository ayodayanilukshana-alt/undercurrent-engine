import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { SvgAsset } from "../assets/svgKit";
import { useTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";
import { SmartText } from "./SmartText";

export type CutoutStyle = "auto" | "polaroid" | "torn" | "gallery" | "glass";

export function resolveImageSrc(imageUrl: string): string {
  if (imageUrl.startsWith("data:") || imageUrl.startsWith("/")) {
    return imageUrl;
  }
  return staticFile(imageUrl);
}

/**
 * Full-bleed continuously moving archival backdrop with cinematic color-grade & gradient scrim.
 */
export const FullBleedBackdrop: React.FC<{
  imageUrl?: string;
  darkness?: number;
}> = ({ imageUrl, darkness = 0.62 }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = useTheme();
  if (!imageUrl) return null;

  const p = interpolate(frame, [0, Math.max(1, durationInFrames)], [0, 1], { extrapolateRight: "clamp" });
  const zoom = interpolate(p, [0, 1], [1.04, 1.16]);
  const dx = Math.sin(frame * 0.04) * 12;
  const dy = Math.cos(frame * 0.03) * 8;

  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <Img
        src={resolveImageSrc(imageUrl)}
        style={{
          width: "100%",
          height: "100%",
          objectFit: "cover",
          transform: `scale(${zoom.toFixed(4)}) translate3d(${dx.toFixed(1)}px, ${dy.toFixed(1)}px, 0)`,
          filter: theme.world === "vintage_collage" ? "sepia(0.28) contrast(1.12) brightness(0.78)" : "contrast(1.16) saturate(0.85)",
        }}
      />
      <AbsoluteFill
        style={{
          background: theme.colors.isDark
            ? `linear-gradient(180deg, rgba(7,10,16,${Math.min(0.88, darkness + 0.14)}) 0%, rgba(7,10,16,${darkness * 0.72}) 45%, rgba(7,10,16,${Math.min(0.95, darkness + 0.25)}) 100%)`
            : `linear-gradient(180deg, rgba(234,226,208,${Math.min(0.9, darkness + 0.18)}) 0%, rgba(234,226,208,${darkness}) 50%, rgba(234,226,208,${Math.min(0.94, darkness + 0.24)}) 100%)`,
        }}
      />
    </AbsoluteFill>
  );
};

export const TornTapeBadge: React.FC<{ text: string; color?: string }> = ({ text, color }) => {
  const theme = useTheme();
  const bg = color || theme.colors.highlightBg;
  const fg = color ? theme.colors.inkOnAccent1 : theme.colors.highlightInk;
  return (
    <div
      style={{
        display: "inline-block",
        backgroundColor: bg,
        color: fg,
        fontFamily: theme.fonts.mono,
        fontSize: 40,
        fontWeight: 800,
        padding: "8px 24px",
        clipPath: "polygon(2% 0%, 98% 4%, 100% 96%, 0% 92%)",
      }}
    >
      {text}
    </div>
  );
};

export const RedMarkerOval: React.FC<{ children: React.ReactNode; delayFrac?: number }> = ({
  children,
  delayFrac = 0.42,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const startF = Math.round(durationInFrames * delayFrac);
  const endF = Math.max(startF + 12, Math.round(durationInFrames * Math.min(0.88, delayFrac + 0.28)));
  const draw = interpolate(frame, [startF, endF], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });

  return (
    <div style={{ position: "relative", display: "inline-block", padding: "12px 34px" }}>
      <div style={{ position: "relative", zIndex: 2 }}>{children}</div>
      <svg
        viewBox="0 0 600 180"
        style={{
          position: "absolute",
          inset: -12,
          width: "calc(100% + 24px)",
          height: "calc(100% + 24px)",
          zIndex: 3,
          pointerEvents: "none",
        }}
      >
        <ellipse
          cx="300"
          cy="90"
          rx="278"
          ry="72"
          fill="none"
          stroke={theme.colors.danger}
          strokeWidth="10"
          strokeLinecap="round"
          strokeDasharray="1300"
          strokeDashoffset={1300 * (1 - draw)}
          transform="rotate(-2 300 90)"
        />
      </svg>
    </div>
  );
};

export const FramedMedia: React.FC<{
  imageUrl?: string;
  fallbackAsset?: string;
  badge?: string;
  caption?: string;
  height?: number;
  width?: number | string;
  cutoutStyle?: CutoutStyle;
  scanner?: boolean;
  tiltDeg?: number;
}> = ({
  imageUrl,
  fallbackAsset = "archive-doc",
  badge,
  caption,
  height = 480,
  width = "100%",
  cutoutStyle = "auto",
  scanner = false,
  tiltDeg,
}) => {
  const theme = useTheme();
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const styleKind: Exclude<CutoutStyle, "auto"> =
    cutoutStyle !== "auto"
      ? cutoutStyle
      : theme.world === "editorial_luxury"
        ? "polaroid"
        : theme.world === "vintage_collage"
          ? "torn"
          : theme.world === "dark_tactical_ui"
            ? "glass"
            : "gallery";

  const kenBurns = interpolate(frame, [0, Math.max(1, durationInFrames)], [1.03, 1.16]);
  const panX = Math.sin(frame * 0.045) * 10;
  const sp = spring({ frame: Math.max(0, frame - 4), fps, config: { damping: 13, stiffness: 220 } });
  const sway = styleKind === "polaroid" ? Math.sin(frame * 0.08) * 2.5 : 0;
  const baseTilt = tiltDeg !== undefined ? tiltDeg : styleKind === "torn" ? -1.6 : styleKind === "polaroid" ? 1.8 : 0;
  const scanStart = Math.round(durationInFrames * 0.3);
  const scanEnd = Math.max(scanStart + 16, Math.round(durationInFrames * 0.85));
  const scanY = interpolate(frame, [scanStart, scanEnd], [8, 90], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  const frameBorder =
    styleKind === "polaroid"
      ? "18px solid #FAF7F0"
      : styleKind === "torn"
        ? `4px solid ${theme.colors.cardInk}`
        : styleKind === "glass"
          ? `3px solid ${theme.colors.accent2}`
          : `4px solid ${hexWithAlpha(theme.colors.accent1, 0.72)}`;

  const boxShadow =
    styleKind === "glass"
      ? `0 28px 72px rgba(0,0,0,0.62), 0 0 38px ${hexWithAlpha(theme.colors.accent2, 0.25)}`
      : "0 30px 76px rgba(0,0,0,0.48)";

  return (
    <div
      style={{
        width,
        position: "relative",
        transformOrigin: styleKind === "polaroid" ? "top center" : "center center",
        transform:
          styleKind === "glass"
            ? `perspective(1100px) rotateY(-4deg) rotate(${(baseTilt + sway).toFixed(2)}deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})`
            : `rotate(${(baseTilt + sway).toFixed(2)}deg) scale(${interpolate(sp, [0, 1], [0.88, 1])})`,
        opacity: interpolate(sp, [0, 0.25], [0, 1], { extrapolateRight: "clamp" }),
      }}
    >
      {styleKind === "polaroid" && (
        <div
          style={{
            position: "absolute",
            top: -54,
            left: "50%",
            marginLeft: -2,
            width: 4,
            height: 58,
            backgroundColor: theme.colors.accent1,
            zIndex: 4,
          }}
        >
          <div
            style={{
              position: "absolute",
              bottom: -8,
              left: -8,
              width: 20,
              height: 20,
              borderRadius: 999,
              backgroundColor: theme.colors.accent1,
              border: `3px solid ${theme.colors.bg}`,
            }}
          />
        </div>
      )}

      {styleKind === "torn" && (
        <div
          style={{
            position: "absolute",
            top: -16,
            left: "50%",
            marginLeft: -70,
            width: 140,
            height: 30,
            backgroundColor: hexWithAlpha(theme.colors.accent1, 0.85),
            transform: "rotate(-2deg)",
            zIndex: 5,
          }}
        />
      )}

      <div
        style={{
          width: "100%",
          height,
          backgroundColor: "#0B111C",
          border: frameBorder,
          borderBottom: styleKind === "polaroid" ? "64px solid #FAF7F0" : frameBorder,
          borderRadius: styleKind === "torn" ? 4 : theme.radius,
          boxShadow,
          overflow: "hidden",
          position: "relative",
          clipPath:
            styleKind === "torn"
              ? "polygon(1% 0%, 99% 1.5%, 100% 98%, 97% 100%, 2% 99%, 0% 96%)"
              : undefined,
        }}
      >
        {imageUrl ? (
          <Img
            src={resolveImageSrc(imageUrl)}
            style={{
              width: "100%",
              height: "100%",
              objectFit: "cover",
              transform: `scale(${kenBurns.toFixed(4)}) translateX(${panX.toFixed(1)}px)`,
              filter:
                styleKind === "torn"
                  ? "sepia(0.18) contrast(1.08)"
                  : styleKind === "gallery"
                    ? "contrast(1.12) saturate(0.92)"
                    : "contrast(1.08)",
            }}
          />
        ) : (
          <div
            style={{
              width: "100%",
              height: "100%",
              background: `linear-gradient(135deg, ${hexWithAlpha(theme.colors.accent2, 0.2)}, ${theme.colors.cardSurface})`,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
            }}
          >
            <SvgAsset
              asset={fallbackAsset}
              theme={theme}
              size={Math.min(280, Math.round(height * 0.65))}
              draw={interpolate(frame, [0, 20], [0, 1], { extrapolateRight: "clamp" })}
            />
          </div>
        )}

        <div
          style={{
            position: "absolute",
            inset: 0,
            background:
              styleKind === "gallery"
                ? "radial-gradient(ellipse at 50% 25%, rgba(255,255,255,0.06), rgba(0,0,0,0.42) 85%)"
                : "linear-gradient(180deg, rgba(0,0,0,0.05) 0%, rgba(0,0,0,0.34) 100%)",
            pointerEvents: "none",
          }}
        />

        {scanner && frame >= scanStart && (
          <div
            style={{
              position: "absolute",
              left: 0,
              right: 0,
              top: `${scanY}%`,
              height: 6,
              backgroundColor: theme.colors.danger,
              boxShadow: `0 0 28px 10px ${hexWithAlpha(theme.colors.danger, 0.55)}`,
              pointerEvents: "none",
            }}
          />
        )}

        {badge && (
          <div
            style={{
              position: "absolute",
              top: 20,
              left: 20,
              backgroundColor: "rgba(11,15,23,0.92)",
              border: `2px solid ${theme.colors.accent1}`,
              color: "#FFFFFF",
              fontFamily: theme.fonts.mono,
              fontSize: 40,
              fontWeight: 800,
              padding: "6px 20px",
              borderRadius: theme.radius,
            }}
          >
            {badge}
          </div>
        )}
      </div>

      {caption && (
        <div
          style={{
            marginTop: styleKind === "polaroid" ? -56 : 16,
            paddingLeft: 18,
            paddingRight: 18,
            fontSize: 40,
            fontWeight: 700,
            color: styleKind === "polaroid" ? "#161A22" : theme.colors.ink,
            textAlign: "center",
            position: "relative",
            zIndex: 5,
          }}
        >
          <SmartText text={caption} />
        </div>
      )}
    </div>
  );
};
