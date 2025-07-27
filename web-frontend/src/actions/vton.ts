"use server";

import { getActiveTeamId } from "@/actions/cookie";
import { api } from "@/lib/api";
import { GenerateVtonRequest, SaveVtonRequest } from "@/types/vton";

export async function generateVtonAction(dto: GenerateVtonRequest) {
  return api.vton.generate(dto);
}

export async function saveVtonAction(dto: SaveVtonRequest) {
  const activeTeamId = await getActiveTeamId();
  return api.vton.save(activeTeamId, dto);
}

export async function listVtonsAction() {
  const activeTeamId = await getActiveTeamId();
  return api.vton.list(activeTeamId);
}

export async function getVtonByIdAction(vtonId: string) {
  const activeTeamId = await getActiveTeamId();
  return api.vton.getById(activeTeamId, vtonId);
}
