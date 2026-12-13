import React from "react";
import type { ResolvedTheme } from "../theme";
import { hexWithAlpha } from "../utils/colorGuard";

export const ASSET_KIT_IDS = [
  "paper-sheet",
  "ruler",
  "globe",
  "shipping-container",
  "canal",
  "gears",
  "clock",
  "microchip",
  "archive-doc",
  "factory",
  "scale",
  "map-pin",
  "book",
  "quill",
  "microscope",
  "building",
  "crane",
  "compass",
  "power-grid",
  "water-pipe",
  "train",
  "cargo-ship",
  "bolt-screw",
  "blueprint-roll",
  "telegraph",
  "coin",
  "ledger-book",
  "bridge",
  "lighthouse",
  "radar",
  "stamp",
  "hourglass",
  "lever",
] as const;

export type AssetKitId = (typeof ASSET_KIT_IDS)[number];
export const ASSET_KIT_SET: ReadonlySet<string> = new Set(ASSET_KIT_IDS);

export const SvgAsset: React.FC<{
  asset: string;
  theme: ResolvedTheme;
  size?: number;
  draw?: number;
}> = ({ asset, theme, size = 220, draw = 1 }) => {
  const ink = theme.colors.ink;
  const a1 = theme.colors.accent1;
  const a2 = theme.colors.accent2;
  const sw = Math.max(2, theme.stroke);
  const fill1 = theme.fillStyle === "outline" ? "none" : hexWithAlpha(a1, theme.fillStyle === "duotone" ? 0.28 : 0.16);
  const fill2 = theme.fillStyle === "outline" ? "none" : hexWithAlpha(a2, theme.fillStyle === "duotone" ? 0.26 : 0.14);
  const dash = 700;
  const dashOffset = dash * (1 - Math.max(0, Math.min(1, draw)));

  const common: React.SVGProps<SVGSVGElement> = {
    width: size,
    height: size,
    viewBox: "0 0 120 120",
    fill: "none",
    stroke: ink,
    strokeWidth: sw,
    strokeLinecap: theme.radius > 0 ? "round" : "square",
    strokeLinejoin: theme.radius > 0 ? "round" : "miter",
  };

  const renderShape = () => {
    switch (asset) {
      case "paper-sheet":
        return (
          <>
            <path d="M28 14 H76 L94 32 V106 H28 Z" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <path d="M76 14 V32 H94" fill={fill1} />
            <line x1="38" y1="48" x2="82" y2="48" stroke={a1} />
            <line x1="38" y1="64" x2="82" y2="64" />
            <line x1="38" y1="80" x2="68" y2="80" />
            <path d="M28 14 L94 106" stroke={a1} strokeDasharray="5 5" strokeWidth={sw * 0.7} />
          </>
        );
      case "ruler":
        return (
          <>
            <rect x="14" y="40" width="92" height="36" rx={theme.radius > 0 ? 4 : 0} fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            {[24, 34, 44, 54, 64, 74, 84, 94].map((x, idx) => (
              <line key={x} x1={x} y1="40" x2={x} y2={idx % 2 === 0 ? 58 : 50} stroke={idx % 2 === 0 ? a1 : ink} />
            ))}
          </>
        );
      case "globe":
        return (
          <>
            <circle cx="60" cy="60" r="44" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <ellipse cx="60" cy="60" rx="20" ry="44" />
            <line x1="16" y1="60" x2="104" y2="60" stroke={a1} />
            <path d="M24 38 Q60 48 96 38" />
            <path d="M24 82 Q60 72 96 82" />
          </>
        );
      case "shipping-container":
        return (
          <>
            <rect x="14" y="34" width="92" height="54" fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            {[28, 40, 52, 64, 76, 88].map((x) => (
              <line key={x} x1={x} y1="42" x2={x} y2="80" stroke={a2} />
            ))}
            <line x1="14" y1="34" x2="106" y2="34" stroke={a1} strokeWidth={sw * 1.2} />
          </>
        );
      case "canal":
        return (
          <>
            <path d="M12 24 L42 24 L48 96 L12 96 Z" fill={fill2} />
            <path d="M108 24 L78 24 L72 96 L108 96 Z" fill={fill2} />
            <path d="M52 16 Q60 44 56 64 T64 104" stroke={a1} strokeWidth={sw * 1.4} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <path d="M46 54 H74" stroke={ink} />
          </>
        );
      case "gears":
        return (
          <>
            <circle cx="46" cy="54" r="22" fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <circle cx="46" cy="54" r="8" fill={theme.colors.bg} />
            <circle cx="82" cy="76" r="15" fill={fill2} stroke={a2} />
            <circle cx="82" cy="76" r="5" fill={theme.colors.bg} />
            {[0, 60, 120, 180, 240, 300].map((deg) => {
              const rad = (deg * Math.PI) / 180;
              return <line key={deg} x1={46 + Math.cos(rad) * 22} y1={54 + Math.sin(rad) * 22} x2={46 + Math.cos(rad) * 29} y2={54 + Math.sin(rad) * 29} stroke={a1} />;
            })}
          </>
        );
      case "clock":
        return (
          <>
            <circle cx="60" cy="60" r="42" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <circle cx="60" cy="60" r="4" fill={a1} stroke={a1} />
            <line x1="60" y1="60" x2="60" y2="32" stroke={a1} strokeWidth={sw * 1.2} />
            <line x1="60" y1="60" x2="82" y2="68" />
          </>
        );
      case "microchip":
        return (
          <>
            <rect x="34" y="34" width="52" height="52" rx={theme.radius > 0 ? 6 : 0} fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="46" y="46" width="28" height="28" fill={fill2} stroke={a2} />
            {[42, 60, 78].map((p) => (
              <React.Fragment key={p}>
                <line x1={p} y1="18" x2={p} y2="34" stroke={a1} />
                <line x1={p} y1="86" x2={p} y2="102" stroke={a1} />
                <line x1="18" y1={p} x2="34" y2={p} />
                <line x1="86" y1={p} x2="102" y2={p} />
              </React.Fragment>
            ))}
          </>
        );
      case "archive-doc":
        return (
          <>
            <rect x="22" y="20" width="66" height="82" fill={fill2} />
            <rect x="32" y="14" width="66" height="82" fill={theme.colors.bg} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="42" y="26" width="24" height="16" fill={fill1} stroke={a1} />
            <line x1="42" y1="54" x2="86" y2="54" />
            <line x1="42" y1="68" x2="86" y2="68" />
            <line x1="42" y1="82" x2="70" y2="82" />
          </>
        );
      case "factory":
        return (
          <>
            <path d="M16 98 V54 L42 68 V54 L68 68 V40 H96 V98 Z" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="80" y="18" width="12" height="22" fill={fill1} stroke={a1} />
            <rect x="28" y="76" width="12" height="12" fill={a1} />
            <rect x="52" y="76" width="12" height="12" fill={a1} />
          </>
        );
      case "scale":
        return (
          <>
            <line x1="60" y1="20" x2="60" y2="96" stroke={a1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="34" y1="96" x2="86" y2="96" />
            <line x1="24" y1="34" x2="96" y2="34" />
            <path d="M24 34 L14 64 H34 Z" fill={fill1} />
            <path d="M96 34 L86 64 H106 Z" fill={fill2} />
          </>
        );
      case "map-pin":
        return (
          <>
            <path d="M60 16 C40 16 26 31 26 50 C26 74 60 104 60 104 C60 104 94 74 94 50 C94 31 80 16 60 16 Z" fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <circle cx="60" cy="48" r="13" fill={theme.colors.bg} stroke={a1} />
          </>
        );
      case "book":
        return (
          <>
            <path d="M18 26 Q40 20 60 30 Q80 20 102 26 V94 Q80 88 60 98 Q40 88 18 94 Z" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="60" y1="30" x2="60" y2="98" stroke={a1} />
            <line x1="28" y1="46" x2="50" y2="48" />
            <line x1="70" y1="48" x2="92" y2="46" />
          </>
        );
      case "quill":
        return (
          <>
            <path d="M94 18 C64 20 38 46 30 82 L50 76 C74 64 90 42 94 18 Z" fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="22" y1="98" x2="84" y2="28" stroke={a1} />
          </>
        );
      case "microscope":
        return (
          <>
            <line x1="34" y1="98" x2="88" y2="98" />
            <path d="M72 98 C86 84 86 58 68 46" stroke={a2} />
            <rect x="42" y="22" width="16" height="44" transform="rotate(-22 50 44)" fill={fill1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="34" y1="78" x2="64" y2="78" stroke={a1} />
          </>
        );
      case "building":
        return (
          <>
            <polygon points="18,42 60,18 102,42" fill={fill1} stroke={a1} />
            <rect x="24" y="42" width="72" height="56" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="40" y1="42" x2="40" y2="98" />
            <line x1="60" y1="42" x2="60" y2="98" />
            <line x1="80" y1="42" x2="80" y2="98" />
          </>
        );
      case "crane":
        return (
          <>
            <line x1="30" y1="100" x2="30" y2="24" strokeWidth={sw * 1.3} />
            <line x1="18" y1="34" x2="96" y2="34" stroke={a1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="30" y1="24" x2="72" y2="34" />
            <line x1="84" y1="34" x2="84" y2="62" />
            <rect x="70" y="62" width="28" height="20" fill={fill1} />
          </>
        );
      case "compass":
        return (
          <>
            <circle cx="60" cy="60" r="42" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <polygon points="60,26 70,60 60,94 50,60" fill={fill1} />
            <polygon points="60,26 70,60 50,60" fill={a1} stroke={a1} />
          </>
        );
      case "power-grid":
        return (
          <>
            <polygon points="40,100 56,20 64,20 80,100" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="30" y1="42" x2="90" y2="42" stroke={a1} />
            <line x1="24" y1="64" x2="96" y2="64" stroke={a1} />
            <line x1="44" y1="84" x2="76" y2="84" />
          </>
        );
      case "water-pipe":
        return (
          <>
            <path d="M16 44 H66 V84 H104" strokeWidth={sw * 3.2} stroke={fill2} />
            <path d="M16 44 H66 V84 H104" stroke={ink} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="46" y="28" width="16" height="32" fill={fill1} stroke={a1} />
          </>
        );
      case "train":
        return (
          <>
            <rect x="26" y="24" width="68" height="58" rx={theme.radius > 0 ? 10 : 0} fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="38" y="34" width="44" height="22" fill={fill1} stroke={a2} />
            <circle cx="42" cy="70" r="5" fill={a1} stroke={a1} />
            <circle cx="78" cy="70" r="5" fill={a1} stroke={a1} />
            <line x1="28" y1="98" x2="42" y2="82" />
            <line x1="92" y1="98" x2="78" y2="82" />
          </>
        );
      case "cargo-ship":
        return (
          <>
            <polygon points="14,70 106,70 92,94 28,94" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="28" y="50" width="24" height="20" fill={fill1} stroke={a1} />
            <rect x="54" y="42" width="22" height="28" fill={fill1} stroke={a2} />
            <rect x="78" y="54" width="16" height="16" fill={fill1} />
          </>
        );
      case "bolt-screw":
        return (
          <>
            <rect x="28" y="20" width="64" height="18" fill={fill1} stroke={a1} />
            <rect x="46" y="38" width="28" height="62" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            {[48, 58, 68, 78, 88].map((y) => (
              <line key={y} x1="42" y1={y} x2="78" y2={y + 4} stroke={ink} />
            ))}
          </>
        );
      case "blueprint-roll":
        return (
          <>
            <rect x="24" y="30" width="74" height="60" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <ellipse cx="24" cy="60" rx="10" ry="30" fill={fill1} stroke={a1} />
            <line x1="44" y1="48" x2="84" y2="48" stroke={a2} />
            <line x1="44" y1="64" x2="84" y2="64" stroke={a2} />
          </>
        );
      case "telegraph":
        return (
          <>
            <rect x="20" y="76" width="80" height="16" fill={fill2} />
            <line x1="34" y1="60" x2="88" y2="48" stroke={a1} strokeWidth={sw * 1.4} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <circle cx="88" cy="48" r="8" fill={fill1} />
            <rect x="54" y="56" width="12" height="20" fill={fill1} />
          </>
        );
      case "coin":
        return (
          <>
            <circle cx="60" cy="60" r="40" fill={fill1} stroke={a1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <circle cx="60" cy="60" r="30" strokeDasharray="6 4" />
            <line x1="60" y1="38" x2="60" y2="82" strokeWidth={sw * 1.2} />
          </>
        );
      case "ledger-book":
        return (
          <>
            <rect x="24" y="18" width="72" height="84" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <line x1="42" y1="18" x2="42" y2="102" stroke={a1} />
            {[36, 52, 68, 84].map((y) => (
              <line key={y} x1="24" y1={y} x2="96" y2={y} stroke={a2} />
            ))}
          </>
        );
      case "bridge":
        return (
          <>
            <line x1="14" y1="74" x2="106" y2="74" strokeWidth={sw * 1.4} />
            <line x1="36" y1="30" x2="36" y2="94" stroke={a1} />
            <line x1="84" y1="30" x2="84" y2="94" stroke={a1} />
            <path d="M14 74 Q36 32 60 74 Q84 32 106 74" fill="none" stroke={a2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
          </>
        );
      case "lighthouse":
        return (
          <>
            <polygon points="44,98 50,36 70,36 76,98" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="48" y="22" width="24" height="14" fill={fill1} stroke={a1} />
            <line x1="76" y1="28" x2="106" y2="18" stroke={a1} />
            <line x1="76" y1="32" x2="106" y2="40" stroke={a1} />
          </>
        );
      case "radar":
        return (
          <>
            <circle cx="60" cy="60" r="42" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <circle cx="60" cy="60" r="24" stroke={a2} />
            <line x1="60" y1="60" x2="90" y2="30" stroke={a1} strokeWidth={sw * 1.4} />
            <circle cx="76" cy="44" r="5" fill={a1} stroke={a1} />
          </>
        );
      case "stamp":
        return (
          <>
            <rect x="22" y="64" width="76" height="20" fill={fill1} stroke={a1} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <path d="M48 64 V42 C48 26 72 26 72 42 V64" fill={fill2} />
            <line x1="18" y1="94" x2="102" y2="94" />
          </>
        );
      case "lever":
        return (
          <>
            <polygon points="46,96 60,64 74,96" fill={fill1} stroke={a1} />
            <line x1="14" y1="74" x2="106" y2="52" stroke={ink} strokeWidth={sw * 1.4} strokeDasharray={dash} strokeDashoffset={dashOffset} />
            <rect x="16" y="48" width="22" height="22" fill={fill2} stroke={a2} />
            <circle cx="96" cy="40" r="8" fill={fill1} stroke={a1} />
          </>
        );
      case "hourglass":
      default:
        return (
          <>
            <line x1="28" y1="18" x2="92" y2="18" />
            <line x1="28" y1="102" x2="92" y2="102" />
            <path d="M36 18 L60 58 L84 18 Z" fill={fill1} />
            <path d="M36 102 L60 62 L84 102 Z" fill={fill2} strokeDasharray={dash} strokeDashoffset={dashOffset} />
          </>
        );
    }
  };

  return <svg {...common}>{renderShape()}</svg>;
};
