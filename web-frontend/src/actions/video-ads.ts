"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import {
  AdVideoGenerationRequest,
  SceneGenerationRequest,
} from "@/types/video-ads";

export async function generateScenesAction(dto: SceneGenerationRequest) {
  return api.videoAds.generate(dto);
}

export async function generateAdVideoAction(dto: AdVideoGenerationRequest) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.videoAds.generateVideo(session.metadata.activeTeamId, dto);
}

export async function getFinalVideoAction(jobId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.videoAds.getFinalVideo(session.metadata.activeTeamId, jobId);
}

export async function getAdStatusAction(adId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.videoAds.getStatus(session.metadata.activeTeamId, adId);
}

export async function finalizeAdVideoAction(video_gcs_uris: string[]) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.videoAds.finalize(session.metadata.activeTeamId, {
    video_gcs_uris,
    transition: "crossfade",
    transition_duration: 1,
  });
}
