"use server";

import { getActiveTeamId } from "@/actions/cookie";
import { api } from "@/lib/api";
import { SaveModelRequest, saveModelSchema } from "@/types/model";

export async function saveModelAction(dto: SaveModelRequest) {
  const validated = saveModelSchema.safeParse(dto);
  if (!validated.success) {
    throw new Error("Invalid input");
  }
  const activeTeamId = await getActiveTeamId();
  return api.models.save(activeTeamId, validated.data);
}

export async function listModelsAction() {
  const activeTeamId = await getActiveTeamId();
  return api.models.list(activeTeamId);
}

export async function getModelByIdAction(modelId: string) {
  const activeTeamId = await getActiveTeamId();
  return api.models.getById(activeTeamId, modelId);
}
