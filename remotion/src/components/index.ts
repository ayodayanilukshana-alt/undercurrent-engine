import type React from "react";
import type { ComponentName } from "../types";
import { BarRace } from "./BarRace";
import { ChapterCard } from "./ChapterCard";
import { DiagramFlow } from "./DiagramFlow";
import { IllustrationScene } from "./IllustrationScene";
import { KineticText } from "./KineticText";
import { MapReveal } from "./MapReveal";
import { QuoteCard } from "./QuoteCard";
import { SourceCard } from "./SourceCard";
import { StatCounter } from "./StatCounter";
import { Timeline } from "./Timeline";
import { Title } from "./Title";

// eslint-disable-next-line @typescript-eslint/no-explicit-any
export const COMPONENT_REGISTRY: Record<ComponentName, React.FC<any>> = {
  Title,
  ChapterCard,
  KineticText,
  Timeline,
  MapReveal,
  DiagramFlow,
  StatCounter,
  BarRace,
  QuoteCard,
  SourceCard,
  IllustrationScene,
};

export {
  Title,
  ChapterCard,
  KineticText,
  Timeline,
  MapReveal,
  DiagramFlow,
  StatCounter,
  BarRace,
  QuoteCard,
  SourceCard,
  IllustrationScene,
};
