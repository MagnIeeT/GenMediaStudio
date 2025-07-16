"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import { GenerateVtonRequest, SaveVtonRequest } from "@/types/vton";

export async function generateVtonAction(dto: GenerateVtonRequest) {
  return api.vton.generate(dto);
}

export async function saveVtonAction(dto: SaveVtonRequest) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.vton.save(session.metadata.activeTeamId, dto);
}

export async function listVtonsAction() {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.vton.list(session.metadata.activeTeamId);
}

export async function getVtonByIdAction(vtonId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.vton.getById(session.metadata.activeTeamId, vtonId);
}
