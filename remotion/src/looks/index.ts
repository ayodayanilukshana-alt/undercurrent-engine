import { editorialCinemaLook } from "./editorial_cinema";
import { noir3dArchiveLook } from "./noir_3d_archive";
import { tacticalAtlasLook } from "./tactical_atlas";
import type { LookFile, LookName } from "./types";
import { vintageDossierLook } from "./vintage_dossier";

export type { LookFile, LookName } from "./types";

export const LOOK_FILES: Record<LookName, LookFile> = {
  vintage_dossier: vintageDossierLook,
  noir_3d_archive: noir3dArchiveLook,
  tactical_atlas: tacticalAtlasLook,
  editorial_cinema: editorialCinemaLook,
};

export function getLookFile(name?: string): LookFile {
  if (name && name in LOOK_FILES) {
    return LOOK_FILES[name as LookName];
  }
  return vintageDossierLook;
}
