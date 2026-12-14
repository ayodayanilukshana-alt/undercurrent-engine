// UNDERCURRENT V7 — 12-Style Multi-Universe Documentary Composition
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import PLAN_RAW from "./v7_plan.json";
import MAP_RAW from "./map_data.json";
import { MapData, V7Plan } from "./types";
import { BeatTransitionShell, V7Fonts, clamp } from "./core";
import {
  CinemaDocBrollRenderer,
  DarkMoodEditRenderer,
  Isometric3DRenderer,
  KineticMotionRenderer,
  StyleRenderProps,
  VectorCharacterRenderer,
  WhiteboardSketchRenderer,
} from "./styles/styles_a";
import {
  ComicMangaRenderer,
  CozyLofiRenderer,
  MapTimelineRenderer,
  RetentionMemeCutRenderer,
  TactileStopMotionRenderer,
  UIWalkthroughRenderer,
} from "./styles/styles_b";

const PLAN = PLAN_RAW as unknown as V7Plan;
const MAP_DATA = MAP_RAW as unknown as MapData;

const renderStyleBeat = (props: StyleRenderProps) => {
  switch (props.style.id) {
    case "whiteboard_sketch":
      return <WhiteboardSketchRenderer {...props} />;
    case "kinetic_motion":
      return <KineticMotionRenderer {...props} />;
    case "vector_character":
      return <VectorCharacterRenderer {...props} />;
    case "cinema_doc_broll":
      return <CinemaDocBrollRenderer {...props} />;
    case "isometric_3d":
      return <Isometric3DRenderer {...props} />;
    case "dark_mood_edit":
      return <DarkMoodEditRenderer {...props} />;
    case "comic_manga":
      return <ComicMangaRenderer {...props} />;
    case "map_timeline":
      return <MapTimelineRenderer {...props} />;
    case "ui_walkthrough":
      return <UIWalkthroughRenderer {...props} />;
    case "tactile_stopmotion":
      return <TactileStopMotionRenderer {...props} />;
    case "retention_memecut":
      return <RetentionMemeCutRenderer {...props} />;
    case "cozy_lofi":
      return <CozyLofiRenderer {...props} />;
    default:
      return <KineticMotionRenderer {...props} />;
  }
};

export const WorldV7: React.FC = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = f / fps;
  const totalS = durationInFrames / fps;
  const fadeOut = interpolate(s, [Math.max(0.5, totalS - 0.5), totalS], [0, 1], clamp);
  const beats = PLAN.beats || [];

  return (
    <AbsoluteFill style={{ background: PLAN.style.bg }}>
      <V7Fonts />
      {beats.map((beat, idx) => {
        const fromF = Math.max(0, Math.round(beat.start_s * fps));
        const nextStart = idx < beats.length - 1 ? Math.round(beats[idx + 1].start_s * fps) : durationInFrames;
        const durF = Math.max(12, Math.min(durationInFrames - fromF, Math.max(Math.round((beat.end_s - beat.start_s) * fps), nextStart - fromF) + 2));
        return (
          <Sequence key={beat.id} from={fromF} durationInFrames={durF} layout="none">
            <BeatTransitionShell beat={beat} style={PLAN.style} isFirst={idx === 0}>
              {renderStyleBeat({
                beat,
                beatIndex: idx,
                totalBeats: beats.length,
                style: PLAN.style,
                language: PLAN.language || "en",
                mapData: MAP_DATA,
              })}
            </BeatTransitionShell>
          </Sequence>
        );
      })}

      <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
      <Audio src={staticFile(PLAN.audioFile || "v7/mix.wav")} />
    </AbsoluteFill>
  );
};
