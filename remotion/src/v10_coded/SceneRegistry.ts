import React from "react";
import { SceneProps } from "./types";
import { Scene_00 } from "./scenes/Scene_00";

export const SCENE_REGISTRY: Record<string, React.FC<SceneProps>> = {
  Scene_00,
};
