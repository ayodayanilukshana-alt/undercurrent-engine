// UNDERCURRENT V10 — Master AI-Coded Scene Sequence Player
// Renders every DeepSeek-authored Scene_XX.tsx in sequence with smooth visual transitions
// (slide_left, slide_up, zoom_punch, ink_wipe, crossfade) + mastered -14 LUFS audio!

import React from "react";
import { AbsoluteFill, Audio, Easing, interpolate, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import MANIFEST_RAW from "./v10_manifest.json";
import { SceneMeta, V10Manifest } from "./types";
import { SCENE_REGISTRY } from "./SceneRegistry";
import { CLAMP, HandText, PinnedPhoto, SketchCanvas } from "./WhiteboardKit";

const MANIFEST = MANIFEST_RAW as unknown as V10Manifest;
const EASE = Easing.bezier(0.32, 0.0, 0.2, 1);

const V10Fonts: React.FC = () => (
  <style>{`
    @font-face { font-family: 'V10Bangers'; src: url('${staticFile("v10/fonts/Bangers-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/Bangers-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V10Anton'; src: url('${staticFile("v10/fonts/Anton-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/Anton-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V10Bebas'; src: url('${staticFile("v10/fonts/BebasNeue-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/BebasNeue-Regular.ttf")}') format('truetype'); font-weight: 400 900; }
    @font-face { font-family: 'V10Hand'; src: url('${staticFile("v10/fonts/PatrickHand-Regular.woff2")}') format('woff2'), url('${staticFile("v10/fonts/PatrickHand-Regular.ttf")}') format('truetype'); font-weight: 400; }
    @font-face { font-family: 'V10Brush'; src: url('${staticFile("v10/fonts/Caveat-Bold.woff2")}') format('woff2'), url('${staticFile("v10/fonts/Caveat-Bold.ttf")}') format('truetype'); font-weight: 700; }
    @font-face { font-family: 'V10Sinhala'; src: url('${staticFile("v10/fonts/NotoSansSinhala-Bold.ttf")}') format('truetype'); font-weight: 700; }
  `}</style>
);

/** Clean zero-placeholder fallback ONLY if a scene component ever throws at runtime */
class SceneErrorGuard extends React.Component<{ meta: SceneMeta; children: React.ReactNode }, { failed: boolean }> {
  constructor(props: { meta: SceneMeta; children: React.ReactNode }) {
    super(props);
    this.state = { failed: false };
  }
  static getDerivedStateFromError() {
    return { failed: true };
  }
  render() {
    if (this.state.failed) {
      const m = this.props.meta;
      const a0 = m.assets?.[0];
      return (
        <SketchCanvas surface={m.surface || "warm_paper"} palette={MANIFEST.palette}>
          <HandText text={m.headline} x={100} y={100} w={1720} start={0} size={82} font="impact" color={MANIFEST.palette.ink} align="center" language={MANIFEST.language} />
          {a0 ? <PinnedPhoto colorSrc={a0.colorSrc} sketchSrc={a0.sketchSrc} mode="polaroid" x={520} y={250} w={880} h={620} start={0} caption={a0.caption} /> : null}
        </SketchCanvas>
      );
    }
    return this.props.children;
  }
}

const TransitionWrapper: React.FC<{ meta: SceneMeta; index: number; children: React.ReactNode }> = ({ meta, index, children }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = f / fps;
  if (index === 0) return <AbsoluteFill>{children}</AbsoluteFill>;
  const trDur = 0.36;
  const p = interpolate(s, [0, trDur], [0, 1], { ...CLAMP, easing: EASE });

  if (meta.transition === "slide_left") {
    return <AbsoluteFill style={{ transform: `translateX(${((1 - p) * 1920).toFixed(1)}px)` }}>{children}</AbsoluteFill>;
  }
  if (meta.transition === "slide_up") {
    return <AbsoluteFill style={{ transform: `translateY(${((1 - p) * 1080).toFixed(1)}px)` }}>{children}</AbsoluteFill>;
  }
  if (meta.transition === "zoom_punch") {
    return <AbsoluteFill style={{ opacity: p, transform: `scale(${(0.92 + 0.08 * p).toFixed(4)})` }}>{children}</AbsoluteFill>;
  }
  if (meta.transition === "ink_wipe") {
    return <AbsoluteFill style={{ clipPath: `inset(0 ${((1 - p) * 100).toFixed(1)}% 0 0)` }}>{children}</AbsoluteFill>;
  }
  return <AbsoluteFill style={{ opacity: p }}>{children}</AbsoluteFill>;
};

export const V10Video: React.FC = () => {
  const f = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const s = f / fps;
  const totalS = durationInFrames / fps;
  const fadeStart = Math.max(0, totalS - 0.55);
  const fadeOut = interpolate(s, [fadeStart, Math.max(fadeStart + 0.05, totalS)], [0, 1], CLAMP);

  return (
    <AbsoluteFill style={{ background: MANIFEST.palette.boardBg, overflow: "hidden" }}>
      <V10Fonts />
      {(MANIFEST.scenes || []).map((sc, idx) => {
        const Comp = SCENE_REGISTRY[sc.id] || SCENE_REGISTRY["Scene_00"];
        return (
          <Sequence key={sc.id} from={sc.startFrame} durationInFrames={Math.max(12, sc.durationInFrames)}>
            <TransitionWrapper meta={sc} index={idx}>
              <SceneErrorGuard meta={sc}>
                <Comp meta={sc} palette={MANIFEST.palette} language={MANIFEST.language || "en"} />
              </SceneErrorGuard>
            </TransitionWrapper>
          </Sequence>
        );
      })}
      <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
      <Audio src={staticFile(MANIFEST.audioFile || "v10/mix.wav")} />
    </AbsoluteFill>
  );
};
