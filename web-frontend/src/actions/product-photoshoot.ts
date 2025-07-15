"use server";

import { api } from "@/lib/api";
import {
  GenerateProductPhotoshootImageRequest,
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
