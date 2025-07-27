"use server";

import { getActiveTeamId } from "@/actions/cookie";
import { api } from "@/lib/api";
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
  const activeTeamId = await getActiveTeamId();
  return api.productPhotoshoot.save(activeTeamId, dto);
}

export async function listPhotoshootsAction() {
  const activeTeamId = await getActiveTeamId();
  return api.productPhotoshoot.list(activeTeamId);
}

export async function getPhotoshootAction(photoshootId: string) {
  const activeTeamId = await getActiveTeamId();
  return api.productPhotoshoot.getById(activeTeamId, photoshootId);
}
