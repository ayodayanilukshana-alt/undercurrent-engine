import React from "react";
import { useTheme } from "../theme";
import { containsSinhala, splitMixedSinhalaRuns } from "../utils/unicodeToFm";

export function formatCase(text: string, textCase: "sentence" | "upper" | "title"): string {
  if (!text || containsSinhala(text)) return text;
  if (textCase === "upper") return text.toUpperCase();
  return text;
}

export const SmartText: React.FC<{
  text: string;
  style?: React.CSSProperties;
  isDisplay?: boolean;
}> = ({ text, style, isDisplay = false }) => {
  const theme = useTheme();
  const baseFont = isDisplay ? theme.fonts.display : theme.fonts.body;
  const formatted = isDisplay ? formatCase(text, theme.fonts.textCase) : text;

  if (!containsSinhala(formatted)) {
    return <span style={{ fontFamily: baseFont, ...style }}>{formatted}</span>;
  }

  const runs = splitMixedSinhalaRuns(formatted);
  return (
    <span style={{ fontFamily: baseFont, lineHeight: 1.38, ...style }}>
      {runs.map((r, i) => (
        <span key={i} style={r.isSinhala ? { fontFamily: '"Noto Sans Sinhala", sans-serif', fontWeight: 600 } : undefined}>
          {r.text}
        </span>
      ))}
    </span>
  );
};
