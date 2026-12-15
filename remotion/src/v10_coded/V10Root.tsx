import React from "react";
import { Composition } from "remotion";
import manifest from "./v10_manifest.json";
import { V10Video } from "./V10Video";
import { V10Thumbnail } from "./V10Thumbnail";

export const V10Root: React.FC = () => {
  const fps = manifest.fps || 24;
  const durationInFrames = Math.max(48, manifest.durationInFrames || 120);
  return (
    <>
      <Composition id="V10Whiteboard" component={V10Video} durationInFrames={durationInFrames} fps={fps} width={1920} height={1080} />
      <Composition id="V10Thumbnail" component={V10Thumbnail} durationInFrames={1} fps={fps} width={1280} height={720} />
    </>
  );
};
