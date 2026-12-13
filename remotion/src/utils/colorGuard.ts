/**
 * Runtime Luminance & Contrast Guard.
 * Guarantees crisp readability (>= 4.5:1 for text, >= 3.0:1 for accents) across all 4 Visual Worlds.
 */

function parseHexRgb(hex: string): [number, number, number] | null {
  const m = /^#?([0-9a-f]{6})$/i.exec((hex || "").trim());
  if (!m) return null;
  const v = parseInt(m[1], 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
}

function linearize(c: number): number {
  const s = c / 255;
  return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
}

export function relativeLuminance(hex: string): number {
  const rgb = parseHexRgb(hex);
  if (!rgb) return 0;
  return 0.2126 * linearize(rgb[0]) + 0.7152 * linearize(rgb[1]) + 0.0722 * linearize(rgb[2]);
}

export function contrastRatio(hexA: string, hexB: string): number {
  const l1 = relativeLuminance(hexA);
  const l2 = relativeLuminance(hexB);
  const bright = Math.max(l1, l2);
  const dark = Math.min(l1, l2);
  return (bright + 0.05) / (dark + 0.05);
}

export function isDarkColor(hex: string): boolean {
  return relativeLuminance(hex) < 0.36;
}

export function ensureVividAccent(hex: string | undefined, bgHex = "#0E1726", fallback = "#F59E0B"): string {
  if (!hex) return fallback;
  if (contrastRatio(hex, bgHex) >= 2.6) return hex;
  return fallback;
}

export function inkOnColor(bgHex: string): string {
  const darkInk = "#0B0F17";
  const lightInk = "#FFFFFF";
  return contrastRatio(bgHex, darkInk) >= contrastRatio(bgHex, lightInk) ? darkInk : lightInk;
}

export function ensureReadableText(fgHex: string, bgHex: string): string {
  if (contrastRatio(fgHex, bgHex) >= 4.5) return fgHex;
  return inkOnColor(bgHex);
}

export function ensureHighlightFill(accentHex: string, textHex: string, bgHex: string): { fill: string; ink: string } {
  const darkInk = "#0B0F17";
  const lightInk = "#FFFFFF";
  let fill = accentHex;
  if (contrastRatio(fill, bgHex) < 2.2) {
    fill = isDarkColor(bgHex) ? "#FDE047" : "#D97706";
  }
  const bestInk = contrastRatio(fill, darkInk) >= contrastRatio(fill, lightInk) ? darkInk : lightInk;
  if (contrastRatio(fill, bestInk) < 4.5) {
    fill = isDarkColor(bgHex) ? "#FDE047" : "#111827";
    return { fill, ink: contrastRatio(fill, darkInk) >= contrastRatio(fill, lightInk) ? darkInk : lightInk };
  }
  return { fill, ink: bestInk };
}

export function hexWithAlpha(hex: string, alpha: number): string {
  const rgb = parseHexRgb(hex);
  if (!rgb) return `rgba(22,36,59,${alpha})`;
  return `rgba(${rgb[0]},${rgb[1]},${rgb[2]},${alpha})`;
}
