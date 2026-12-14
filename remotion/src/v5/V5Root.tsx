import React from "react";
import { Composition } from "remotion";
import plan from "./v5_plan.json";
import { WorldV5 } from "./WorldV5";

export const V5Root: React.FC = () => {
  const fps = plan.fps || 24;
  const durationInFrames = Math.max(48, plan.durationInFrames || 1080);
  return (
    <Composition
      id="V5Doc"
      component={WorldV5}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
    />
  );
};
