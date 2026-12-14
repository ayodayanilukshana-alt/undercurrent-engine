// UNDERCURRENT V5 — Data-Driven Dynamic Spatial World Composition
// Renders ANY AI-directed sequence of 12 Senior-Editor modules (45s previews OR 15-min long-form docs)
// with zero TypeScript codegen failures and full --frames=START-END chunk rendering compatibility.

import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile } from "remotion";
import PLAN_RAW from "./v5_plan.json";
import MAP_RAW from "./map_data.json";
import {
  BurnFlash,
  FilmAndLightingLayer,
  Gate,
  K,
  V5Fonts,
  WorldCam,
  WorldProvider,
  WorldSurface,
  clamp,
  useSec,
} from "./primitives";
import {
  ArchivalPrintPair,
  BlueprintSchematic,
  DateRollHero,
  EnvelopeDispatch,
  EvidenceDocumentHighlight,
  EvidenceStringBoard,
  FinancialBarCompare,
  LivingGeoMap,
  MagnatesCutoutStage,
  MagnatesImpactTitle,
  MapData,
  ModuleNode,
  NetworkNodeGraph,
  SpotlightSilhouetteStat,
} from "./modules";

interface V5Plan {
  fps: number;
  durationInFrames: number;
  durationSeconds: number;
  world: string;
  audioFile: string;
  topic: string;
  bounds: { minX: number; minY: number; width: number; height: number };
  camera: K[];
  shakes: number[];
  flashes: number[];
  nodes: ModuleNode[];
}

const PLAN = PLAN_RAW as unknown as V5Plan;
const MAP_DATA = MAP_RAW as unknown as MapData;

const renderNode = (node: ModuleNode) => {
  switch (node.type) {
    case "date_roll_hero":
      return <DateRollHero key={node.id} node={node} />;
    case "magnates_impact_title":
      return <MagnatesImpactTitle key={node.id} node={node} />;
    case "archival_print_pair":
      return <ArchivalPrintPair key={node.id} node={node} />;
    case "magnates_cutout_stage":
      return <MagnatesCutoutStage key={node.id} node={node} />;
    case "spotlight_stat":
      return <SpotlightSilhouetteStat key={node.id} node={node} />;
    case "evidence_doc_highlight":
      return <EvidenceDocumentHighlight key={node.id} node={node} />;
    case "network_node_graph":
      return <NetworkNodeGraph key={node.id} node={node} />;
    case "financial_bar_compare":
      return <FinancialBarCompare key={node.id} node={node} />;
    case "blueprint_schematic":
      return <BlueprintSchematic key={node.id} node={node} />;
    case "envelope_dispatch":
      return <EnvelopeDispatch key={node.id} node={node} />;
    case "living_geo_map":
      return <LivingGeoMap key={node.id} node={node} mapData={MAP_DATA} />;
    case "evidence_string_board":
      return <EvidenceStringBoard key={node.id} node={node} />;
    default:
      return null;
  }
};

export const WorldV5: React.FC = () => {
  const { s, durationS } = useSec();
  const fadeOut = interpolate(s, [Math.max(0.5, durationS - 0.6), durationS], [0, 1], clamp);
  const bounds = PLAN.bounds || { minX: 0, minY: 0, width: 10000, height: 6000 };

  return (
    <WorldProvider world={PLAN.world}>
      <V5Fonts />
      <AbsoluteFill style={{ background: "#0b0a0a" }}>
        <Gate shakes={PLAN.shakes || []}>
          <WorldCam keys={PLAN.camera || [{ t: 0, x: 960, y: 540, z: 1 }]}>
            <WorldSurface minX={bounds.minX} minY={bounds.minY} width={bounds.width} height={bounds.height} />
            {(PLAN.nodes || []).map(renderNode)}
          </WorldCam>
        </Gate>

        {(PLAN.flashes || []).map((ft, i) => (
          <BurnFlash key={i} t={ft} dur={0.44} />
        ))}
        <FilmAndLightingLayer />
        <AbsoluteFill style={{ background: "#000", opacity: fadeOut, pointerEvents: "none" }} />
        <Audio src={staticFile(PLAN.audioFile || "v5/mix.wav")} />
      </AbsoluteFill>
    </WorldProvider>
  );
};
