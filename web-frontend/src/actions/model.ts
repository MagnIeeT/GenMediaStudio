"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import { SaveModelRequest, saveModelSchema } from "@/types/model";

export async function saveModelAction(dto: SaveModelRequest) {
  const validated = saveModelSchema.safeParse(dto);
  if (!validated.success) {
    throw new Error("Invalid input");
  }
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.models.save(session.metadata.activeTeamId, validated.data);
}

export async function listModelsAction() {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.models.list(session.metadata.activeTeamId);
}

export async function getModelByIdAction(modelId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.models.getById(session.metadata.activeTeamId, modelId);
}
