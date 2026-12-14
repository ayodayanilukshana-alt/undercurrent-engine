import React from "react";
import { Composition } from "remotion";
import manifest from "./v4_manifest.json";
import { WorldGenerated } from "./WorldGenerated";

export const V4Root: React.FC = () => {
  const fps = manifest.fps || 24;
  const durationInFrames = Math.max(48, manifest.durationInFrames || 1080);
  return (
    <Composition
      id="V4Doc"
      component={WorldGenerated}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
    />
  );
};
