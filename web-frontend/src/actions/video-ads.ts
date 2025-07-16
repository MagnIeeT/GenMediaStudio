"use server";

import { api } from "@/lib/api";
import { SceneGenerationRequest } from "@/types/video-ads";

export async function generateScenesAction(dto: SceneGenerationRequest) {
  return api.videoAds.generate(dto);
}
