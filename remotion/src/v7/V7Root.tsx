import React from "react";
import { Composition } from "remotion";
import plan from "./v7_plan.json";
import { WorldV7 } from "./WorldV7";

export const V7Root: React.FC = () => {
  const fps = plan.fps || 24;
  const durationInFrames = Math.max(48, plan.durationInFrames || 720);
  return (
    <Composition
      id="V7Doc"
      component={WorldV7}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
    />
  );
};
