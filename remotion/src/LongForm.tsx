import React from "react";
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COMPONENT_REGISTRY } from "./components";
import { BackgroundLayer, CameraRig, ThemeProvider, useTheme } from "./theme";
import type { LongFormProps, SceneItem, StyleDNA, VisualWorldKind } from "./types";

const SceneContent: React.FC<{ scene: SceneItem; sceneIndex: number }> = ({ scene, sceneIndex }) => {
  const frame = useCurrentFrame();
  const theme = useTheme();
  const { durationInFrames } = useVideoConfig();

  const enterP = interpolate(frame, [0, 6], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: theme.ease,
  });
  const exitP =
    durationInFrames > 12
      ? interpolate(frame, [durationInFrames - 4, durationInFrames], [1, 0.92], {
          extrapolateLeft: "clamp",
          extrapolateRight: "clamp",
        })
      : 1;

  const Component = COMPONENT_REGISTRY[scene.component];
  if (!Component) {
    throw new Error(`Unknown scene component: ${scene.component}`);
  }

  const wm = typeof scene.props?.watermark === "string" ? scene.props.watermark : "UNDERCURRENT";

  return (
    <AbsoluteFill>
      <BackgroundLayer watermarkText={wm} />
      <AbsoluteFill
        style={{
          opacity: enterP * exitP,
          transform: `translateY(${interpolate(enterP, [0, 1], [14, 0]).toFixed(2)}px)`,
        }}
      >
        <CameraRig sceneIndex={sceneIndex}>
          <Component {...scene.props} />
        </CameraRig>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const SceneWrapper: React.FC<{ scene: SceneItem; sceneIndex: number; styleDna: StyleDNA }> = ({
  scene,
  sceneIndex,
  styleDna,
}) => {
  const worldOverride = scene.props?.worldOverride as VisualWorldKind | undefined;
  if (worldOverride) {
    return (
      <ThemeProvider dna={styleDna} worldOverride={worldOverride}>
        <SceneContent scene={scene} sceneIndex={sceneIndex} />
      </ThemeProvider>
    );
  }
  return <SceneContent scene={scene} sceneIndex={sceneIndex} />;
};

const ProgressRule: React.FC = () => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const theme = useTheme();
  const pct = durationInFrames > 1 ? (frame / (durationInFrames - 1)) * 100 : 0;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        bottom: 0,
        height: 5,
        backgroundColor: "rgba(0,0,0,0.14)",
        pointerEvents: "none",
        zIndex: 50,
      }}
    >
      <div
        style={{
          width: `${Math.min(100, Math.max(0, pct)).toFixed(3)}%`,
          height: "100%",
          backgroundColor: theme.colors.accent1,
        }}
      />
    </div>
  );
};

export const LongForm: React.FC<LongFormProps> = ({ style_dna, scenes_data, audio_path }) => {
  const fps = scenes_data?.fps || 24;
  const scenes = scenes_data?.scenes || [];

  return (
    <ThemeProvider dna={style_dna}>
      <AbsoluteFill>
        {audio_path ? <Audio src={audio_path.startsWith("/") ? audio_path : staticFile(audio_path)} /> : null}
        {scenes.map((scene, idx) => {
          const startFrame = Math.round(scene.start_s * fps);
          const endFrame = Math.round(scene.end_s * fps);
          const durationInFrames = Math.max(1, endFrame - startFrame);
          return (
            <Sequence key={scene.id} from={startFrame} durationInFrames={durationInFrames}>
              <SceneWrapper scene={scene} sceneIndex={idx} styleDna={style_dna} />
            </Sequence>
          );
        })}
        <ProgressRule />
      </AbsoluteFill>
    </ThemeProvider>
  );
};
