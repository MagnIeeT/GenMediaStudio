"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import {
  GenerateProductPhotoshootImageRequest,
  SaveProductPhotoshootResultRequest,
  SuggestProductPhotoshootPromptRequest,
} from "@/types/product-photoshoot";

export async function suggestPromptAction(
  dto: SuggestProductPhotoshootPromptRequest
) {
  return api.productPhotoshoot.suggestPrompt(dto);
}

export async function generateImageAction(
  dto: GenerateProductPhotoshootImageRequest
) {
  return api.productPhotoshoot.generateImage(dto);
}

export async function savePhotoshootAction(
  dto: SaveProductPhotoshootResultRequest
) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productPhotoshoot.save(session.metadata.activeTeamId, dto);
}

export async function listPhotoshootsAction() {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productPhotoshoot.list(session.metadata.activeTeamId);
}

export async function getPhotoshootAction(photoshootId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productPhotoshoot.getById(
    session.metadata.activeTeamId,
    photoshootId
  );
}
