// Storybook-like frame 0 / middle / last still check for every component in COMPONENT_REGISTRY.
import React from "react";
import { COMPONENT_REGISTRY } from "../src/components";
import { theQuietStandardDna } from "../src/themes/the-quiet-standard";
import sampleProps from "./sample_props.json";
import type { ComponentName, LongFormProps } from "../src/types";

const typed = sampleProps as unknown as LongFormProps;

export const COMPONENT_STILL_SAMPLES: Record<ComponentName, { props: Record<string, unknown>; frames: [number, number, number] }> = {
  Title: { props: typed.scenes_data.scenes[0].props, frames: [0, 36, 71] },
  KineticText: { props: typed.scenes_data.scenes[1].props, frames: [0, 30, 59] },
  IllustrationScene: { props: typed.scenes_data.scenes[2].props, frames: [0, 36, 71] },
  ChapterCard: { props: typed.scenes_data.scenes[3].props, frames: [0, 30, 59] },
  QuoteCard: { props: typed.scenes_data.scenes[4].props, frames: [0, 30, 59] },
  Timeline: { props: typed.scenes_data.scenes[5].props, frames: [0, 36, 71] },
  MapReveal: { props: typed.scenes_data.scenes[6].props, frames: [0, 36, 71] },
  DiagramFlow: { props: typed.scenes_data.scenes[7].props, frames: [0, 36, 71] },
  StatCounter: { props: typed.scenes_data.scenes[8].props, frames: [0, 30, 59] },
  BarRace: { props: typed.scenes_data.scenes[9].props, frames: [0, 30, 59] },
  SourceCard: { props: typed.scenes_data.scenes[10].props, frames: [0, 30, 59] },
};

export function verifyRegistryCompleteness(): boolean {
  const keys = Object.keys(COMPONENT_REGISTRY) as ComponentName[];
  return keys.every((k) => Boolean(COMPONENT_STILL_SAMPLES[k]) && React.isValidElement(React.createElement(COMPONENT_REGISTRY[k], COMPONENT_STILL_SAMPLES[k].props)));
}

export { theQuietStandardDna };
