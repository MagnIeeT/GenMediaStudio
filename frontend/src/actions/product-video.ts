"use server";

import { getActiveTeamId } from "@/actions/cookie";
import { api } from "@/lib/api";
import { GenerateProductVideoRequest } from "@/types/product-video";

export async function generateProductVideoAction(
  dto: GenerateProductVideoRequest
) {
  const activeTeamId = await getActiveTeamId();
  return api.productVideo.generateVideo(activeTeamId, dto);
}

export async function listProductVideosAction(
  pageSize: number = 10,
  pageToken?: string
) {
  const activeTeamId = await getActiveTeamId();
  return api.productVideo.list(activeTeamId, pageSize, pageToken);
}

export async function getProductVideoByIdAction(jobId: string) {
  const activeTeamId = await getActiveTeamId();
  return api.productVideo.getById(activeTeamId, jobId);
}
