import React from "react";
import { Composition } from "remotion";
import plan from "./v9_plan.json";
import { WorldV9 } from "./WorldV9";
import { ThumbnailStudio } from "./ThumbnailStudio";

export const V9Root: React.FC = () => {
  const fps = plan.fps || 24;
  const durationInFrames = Math.max(48, plan.durationInFrames || 1080);
  return (
    <>
      <Composition
        id="V9Whiteboard"
        component={WorldV9}
        durationInFrames={durationInFrames}
        fps={fps}
        width={1920}
        height={1080}
      />
      <Composition
        id="V9Thumbnail"
        component={ThumbnailStudio}
        durationInFrames={1}
        fps={fps}
        width={1280}
        height={720}
      />
    </>
  );
};
