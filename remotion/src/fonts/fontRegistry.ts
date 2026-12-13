// Bundled offline @fontsource woff2 imports — zero network access at render time.
import "@fontsource/inter/400.css";
import "@fontsource/inter/600.css";
import "@fontsource/inter/700.css";
import "@fontsource/inter/800.css";
import "@fontsource/space-grotesk/500.css";
import "@fontsource/space-grotesk/700.css";
import "@fontsource/playfair-display/600.css";
import "@fontsource/playfair-display/700.css";
import "@fontsource/playfair-display/800.css";
import "@fontsource/ibm-plex-mono/500.css";
import "@fontsource/ibm-plex-mono/700.css";
import "@fontsource/noto-sans-sinhala/500.css";
import "@fontsource/noto-sans-sinhala/600.css";
import "@fontsource/noto-sans-sinhala/700.css";

export const OFFLINE_FONTS = {
  inter: '"Inter", sans-serif',
  spaceGrotesk: '"Space Grotesk", "Inter", sans-serif',
  playfairDisplay: '"Playfair Display", Georgia, serif',
  ibmPlexMono: '"IBM Plex Mono", monospace',
  notoSansSinhala: '"Noto Sans Sinhala", "Inter", sans-serif',
} as const;

export function resolveOfflineFont(requested: string | undefined, role: "display" | "body" | "mono"): string {
  const key = (requested || "").trim().toLowerCase();
  if (role === "mono") {
    return `${OFFLINE_FONTS.ibmPlexMono}`;
  }
  if (key.includes("sinhala")) {
    return OFFLINE_FONTS.notoSansSinhala;
  }
  if (key.includes("playfair") || key.includes("serif") || key.includes("merriweather") || key.includes("lora")) {
    return `${OFFLINE_FONTS.playfairDisplay}, ${OFFLINE_FONTS.notoSansSinhala}`;
  }
  if (key.includes("space grotesk") || key.includes("grotesk") || key.includes("syne") || key.includes("outfit")) {
    return `${OFFLINE_FONTS.spaceGrotesk}, ${OFFLINE_FONTS.notoSansSinhala}`;
  }
  return `${OFFLINE_FONTS.inter}, ${OFFLINE_FONTS.notoSansSinhala}`;
}
