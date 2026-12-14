import React from "react";
import { Composition } from "remotion";
import plan from "./v8_plan.json";
import { WorldWhiteboard } from "./WorldWhiteboard";
import { ThumbnailWhiteboard } from "./ThumbnailWhiteboard";

export const V8Root: React.FC = () => {
  const fps = plan.fps || 24;
  const durationInFrames = Math.max(48, plan.durationInFrames || 1080);
  return (
    <>
      <Composition
        id="V8Whiteboard"
        component={WorldWhiteboard}
        durationInFrames={durationInFrames}
        fps={fps}
        width={1920}
        height={1080}
      />
      <Composition
        id="V8Thumbnail"
        component={ThumbnailWhiteboard}
        durationInFrames={1}
        fps={fps}
        width={1280}
        height={720}
      />
    </>
  );
};
