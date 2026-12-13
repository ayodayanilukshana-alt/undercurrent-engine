import React from "react";
import { Composition } from "remotion";
import sampleProps from "../test/sample_props.json";
import { LongForm } from "./LongForm";
import type { LongFormProps } from "./types";

const DEFAULT_PROPS = sampleProps as unknown as LongFormProps;

export const RemotionRoot: React.FC = () => (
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
);
