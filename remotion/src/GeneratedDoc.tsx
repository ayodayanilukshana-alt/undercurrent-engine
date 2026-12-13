import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { GENERATED_CHAPTERS } from "./generated/chapters";
import type { LookName } from "./looks";
import { BurnFlash, FilmLayer, LookProvider, PaperSweepTransition } from "./toolkit";

export interface GeneratedChapterEntry {
  id: string | number;
  start_s: number;
  end_s: number;
  transition?: "burn" | "paper" | "none";
}

export interface GeneratedDocProps {
  look?: LookName;
  fps?: number;
  width?: number;
  height?: number;
  audio_path?: string;
  grain_prefix?: string;
  chapters: GeneratedChapterEntry[];
}

export const GeneratedDoc: React.FC<GeneratedDocProps> = ({
  look = "noir_3d_archive",
  fps = 24,
  audio_path,
  grain_prefix,
  chapters = [],
}) => {
  const safeChapters = chapters.length > 0 ? chapters : [{ id: "0", start_s: 0, end_s: 8, transition: "none" as const }];

  return (
    <LookProvider look={look}>
      <AbsoluteFill>
        {audio_path ? <Audio src={audio_path.startsWith("/") ? audio_path : staticFile(audio_path)} /> : null}
        {safeChapters.map((ch, idx) => {
          const Comp = GENERATED_CHAPTERS[String(ch.id)] || GENERATED_CHAPTERS["0"];
          const from = Math.round(Number(ch.start_s || 0) * fps);
          const end = Math.round(Number(ch.end_s || 8) * fps);
          const durationInFrames = Math.max(1, end - from);
          return (
            <Sequence key={`${ch.id}-${idx}`} from={from} durationInFrames={durationInFrames}>
              <Comp startS={Number(ch.start_s || 0)} />
            </Sequence>
          );
        })}
        {safeChapters.slice(1).map((ch, idx) =>
          ch.transition === "paper" ? (
            <PaperSweepTransition key={`tr-${idx}`} t={ch.start_s} />
          ) : (
            <BurnFlash key={`tr-${idx}`} t={ch.start_s} dur={0.42} />
          )
        )}
        <FilmLayer grainPrefix={grain_prefix} />
      </AbsoluteFill>
    </LookProvider>
  );
};
