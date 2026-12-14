// UNDERCURRENT V6 — Multi-Engine Fast-Cut 2D/3D Master Composition
import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import PLAN_RAW from "./v6_plan.json";
import MAP_RAW from "./map_data.json";
import { MapData, V6Plan } from "./types";
import { EngineBackdrop, GlobalFilmOverlay, ShotTransitionShell, V6Fonts, clamp } from "./core";
import { renderShot } from "./engines/shots";

const PLAN = PLAN_RAW as unknown as V6Plan;
const MAP_DATA = MAP_RAW as unknown as MapData;

export const WorldV6: React.FC = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = f / fps;
  const totalS = durationInFrames / fps;
  const fadeOut = interpolate(s, [Math.max(0.4, totalS - 0.5), totalS], [0, 1], clamp);
  const dna = PLAN.channel;

  return (
    <AbsoluteFill style={{ background: dna.palette.bg }}>
      <V6Fonts />
      <EngineBackdrop dna={dna} />

      {(PLAN.shots || []).map((shot, idx) => {
        const fromF = Math.max(0, Math.round(shot.start_s * fps));
        const endF = Math.min(durationInFrames, Math.max(fromF + 12, Math.round(shot.end_s * fps) + 4));
        return (
          <Sequence key={shot.id} from={fromF} durationInFrames={endF - fromF} layout="none">
            <ShotTransitionShell shot={shot} dna={dna} isFirst={idx === 0}>
              {renderShot(shot, dna, MAP_DATA)}
            </ShotTransitionShell>
          </Sequence>
        );
      })}

      <GlobalFilmOverlay dna={dna} />
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
      <Audio src={staticFile(PLAN.audioFile || "v6/mix.wav")} />
    </AbsoluteFill>
  );
};
