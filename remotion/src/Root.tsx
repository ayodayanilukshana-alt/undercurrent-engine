import React from "react";
import { Composition } from "remotion";
import sampleProps from "../test/sample_props.json";
import { GeneratedDoc, type GeneratedDocProps } from "./GeneratedDoc";
import { LongForm } from "./LongForm";
import type { LongFormProps } from "./types";

const DEFAULT_PROPS = sampleProps as unknown as LongFormProps;
const DEFAULT_V3_PROPS: GeneratedDocProps = {
  look: "noir_3d_archive",
  fps: 24,
  width: 1920,
  height: 1080,
  chapters: [{ id: "0", start_s: 0, end_s: 8, transition: "none" }],
};

export const RemotionRoot: React.FC = () => (
  <>
    <Composition
      id="LongForm"
      component={LongForm as unknown as React.ComponentType<Record<string, unknown>>}
      durationInFrames={720}
      fps={24}
      width={1920}
      height={1080}
      defaultProps={DEFAULT_PROPS as unknown as Record<string, unknown>}
      calculateMetadata={({ props }) => {
        const typed = props as unknown as LongFormProps;
        const fps = typed.scenes_data?.fps || 24;
        const scenes = typed.scenes_data?.scenes || [];
        const maxEndS = scenes.reduce((acc, s) => Math.max(acc, Number(s.end_s) || 0), 0);
        const durationInFrames = Math.max(24, Math.round(maxEndS * fps));
        return {
          durationInFrames,
          fps,
          width: typed.scenes_data?.width || 1920,
          height: typed.scenes_data?.height || 1080,
        };
      }}
    />
    <Composition
      id="GeneratedDoc"
      component={GeneratedDoc as unknown as React.ComponentType<Record<string, unknown>>}
      durationInFrames={192}
      fps={24}
      width={1920}
      height={1080}
      defaultProps={DEFAULT_V3_PROPS as unknown as Record<string, unknown>}
      calculateMetadata={({ props }) => {
        const typed = props as unknown as GeneratedDocProps;
        const fps = typed.fps || 24;
        const chapters = typed.chapters || [];
        const maxEndS = chapters.reduce((acc, c) => Math.max(acc, Number(c.end_s) || 0), 0);
        const durationInFrames = Math.max(24, Math.round(maxEndS * fps));
        return {
          durationInFrames,
          fps,
          width: typed.width || 1920,
          height: typed.height || 1080,
        };
      }}
    />
  </>
);
