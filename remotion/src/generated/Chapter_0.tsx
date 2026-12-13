import React from "react";
import {
  CameraWorld,
  Gate,
  MetricCallout,
  ThreeStage,
  TypewriterStamp,
  type K,
} from "../toolkit";

const CAM: K[] = [
  { t: 0, x: 960, y: 540, z: 1.0, rx: 1.0, ry: -0.8 },
  { t: 4.5, x: 1020, y: 520, z: 1.08, rx: 0.4, ry: 0.6 },
  { t: 8.0, x: 1620, y: 660, z: 1.02, rx: -0.6, ry: 0.8 },
];

export const Chapter_0: React.FC<{ startS?: number }> = () => {
  return (
    <Gate shakes={[1.0]}>
      <CameraWorld keys={CAM}>
        <ThreeStage w={3200} h={2000} />
        <TypewriterStamp
          kicker="UNDERCURRENT V3"
          headline="The AI Senior Editor Engine"
          stampText="CASE FILE OPEN"
          t={0.2}
          stampT={1.0}
          x={960}
          y={520}
        />
        <MetricCallout
          from={0}
          to={1925}
          unit="PARIS ARCHIVE"
          label="CONTINUOUS VIRTUAL CAMERA RIG"
          sublabel="Generated bespoke TSX chapters with synced frame SFX."
          x={1620}
          y={660}
          t={4.2}
          dur={1.0}
        />
      </CameraWorld>
    </Gate>
  );
};

export default Chapter_0;
