import React from "react";
import Chapter_0 from "./Chapter_0";

export type GeneratedChapterComponent = React.FC<{ startS?: number }>;

export const GENERATED_CHAPTERS: Record<string, GeneratedChapterComponent> = {
  "0": Chapter_0,
};
