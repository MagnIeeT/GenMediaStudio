"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import { GenerateProductVideoRequest } from "@/types/product-video";

export async function generateProductVideoAction(
  dto: GenerateProductVideoRequest
) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productVideo.generateVideo(session.metadata.activeTeamId, dto);
}

export async function listProductVideosAction(
  pageSize: number = 10,
  pageToken?: string
) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productVideo.list(
    session.metadata.activeTeamId,
    pageSize,
    pageToken
  );
}

export async function getProductVideoByIdAction(jobId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productVideo.getById(session.metadata.activeTeamId, jobId);
}
