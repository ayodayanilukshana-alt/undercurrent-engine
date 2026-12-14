import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile } from "remotion";
import manifest from "./v4_manifest.json";
import {
  DateTitlePlate,
  FilmLayer,
  Gate,
  K,
  LookProvider,
  V4Fonts,
  WorldCam,
  WorldDesk,
  clamp,
  useSec,
} from "./kit";

const CAM: K[] = [
  { t: 0, x: 960, y: 540, z: 1 },
  { t: 10, x: 960, y: 530, z: 1.06 },
];

export const WorldGenerated: React.FC = () => {
  const { s, durationS } = useSec();
  const fadeOut = interpolate(s, [Math.max(0.5, durationS - 0.5), durationS], [0, 1], clamp);
  return (
    <LookProvider look={manifest.look}>
      <V4Fonts />
      <AbsoluteFill style={{ background: "#12100e" }}>
        <Gate>
          <WorldCam keys={CAM}>
            <WorldDesk w={4000} h={2400} />
            <DateTitlePlate
              x={960}
              y={540}
              eyebrow="UNDERCURRENT V4"
              tEyebrow={0.15}
              yearFrom={1900}
              yearTo={1925}
              tYear={0.9}
              tYearEnd={1.8}
              subtitle="SENIOR EDITOR ENGINE"
            />
          </WorldCam>
        </Gate>
        <FilmLayer />
        <AbsoluteFill style={{ background: "#000", opacity: fadeOut }} />
        <Audio src={staticFile(manifest.audioFile || "v4/mix.wav")} />
      </AbsoluteFill>
    </LookProvider>
  );
};
