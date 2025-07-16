"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import {
  GenerateProductContextualizationImageRequest,
  SaveProductContextualizationRequest,
} from "@/types/product-contextualization";

export async function generateImageAction(
  dto: GenerateProductContextualizationImageRequest
) {
  return api.productContextualization.generateImage(dto);
}

export async function saveResultAction(
  dto: SaveProductContextualizationRequest
) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productContextualization.saveResult(
    session.metadata.activeTeamId,
    dto
  );
}

export async function listResultsAction() {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productContextualization.list(session.metadata.activeTeamId);
}
