import React from "react";
import { Composition } from "remotion";
import plan from "./v6_plan.json";
import { WorldV6 } from "./WorldV6";

export const V6Root: React.FC = () => {
  const fps = plan.fps || 24;
  const durationInFrames = Math.max(48, plan.durationInFrames || 720);
  return (
    <Composition
      id="V6Doc"
      component={WorldV6}
      durationInFrames={durationInFrames}
      fps={fps}
      width={1920}
      height={1080}
    />
  );
};
