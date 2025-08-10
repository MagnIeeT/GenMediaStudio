"use server";

import { getActiveTeamId } from "@/actions/cookie";
import { api } from "@/lib/api";
import {
  AdVideoGenerationRequest,
  SceneGenerationRequest,
} from "@/types/video-ads";

export async function generateScenesAction(dto: SceneGenerationRequest) {
  return api.videoAds.generate(dto);
}

export async function generateAdVideoAction(dto: AdVideoGenerationRequest) {
  const activeTeamId = await getActiveTeamId();
  return api.videoAds.generateVideo(activeTeamId, dto);
}

export async function getFinalVideoAction(jobId: string) {
  const activeTeamId = await getActiveTeamId();
  return api.videoAds.getFinalVideo(activeTeamId, jobId);
}

export async function getAdStatusAction(adId: string) {
  const activeTeamId = await getActiveTeamId();
  return api.videoAds.getStatus(activeTeamId, adId);
}

export async function finalizeAdVideoAction(video_gcs_uris: string[]) {
  const activeTeamId = await getActiveTeamId();
  return api.videoAds.finalize(activeTeamId, {
    video_gcs_uris,
    transition: "crossfade",
    transition_duration: 1,
  });
}
