import React from "react";
import { SceneProps } from "../types";
import { ArtistHand, HandText, LiveArrow, LiveCircle, LiveLine, PinnedPhoto, SketchCanvas, SketchProp } from "../WhiteboardKit";

export const Scene_00: React.FC<SceneProps> = ({ meta, palette, language }) => {
  const a0 = meta.assets?.[0];
  return (
    <SketchCanvas surface={meta.surface || "warm_paper"} palette={palette} zoomFrom={1.0} zoomTo={1.04}>
      <HandText text={meta.headline} x={90} y={64} w={1100} start={0.15} dur={0.9} size={78} font="impact" color={palette.ink} language={language} />
      {a0 ? (
        <PinnedPhoto colorSrc={a0.colorSrc} sketchSrc={a0.sketchSrc} mode="polaroid" x={1080} y={140} w={720} h={540} start={0.4} caption={a0.caption} rotate={2} language={language} />
      ) : null}
      <svg width={1920} height={1080} style={{ position: "absolute", inset: 0, pointerEvents: "none" }}>
        <LiveLine x1={90} y1={172} x2={820} y2={168} start={0.4} end={1.2} color={palette.accent} width={8} />
        <LiveCircle cx={420} cy={520} rx={210} ry={175} start={0.9} end={2.0} color={palette.accent2} width={7} />
        <SketchProp prop="lightbulb" x={250} y={350} scale={1.0} start={1.1} />
        <LiveArrow from={[650, 520]} via={[860, 410]} to={[1055, 450]} start={1.8} end={2.7} color={palette.accent} width={8} />
        <ArtistHand waypoints={[[0.2, 120, 170, palette.accent], [1.2, 820, 168, palette.accent], [2.0, 560, 420, palette.accent2], [2.8, 1055, 450, palette.accent]]} />
      </svg>
    </SketchCanvas>
  );
};
