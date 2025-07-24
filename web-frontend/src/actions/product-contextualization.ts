"use server";

import { api } from "@/lib/api";
import { auth } from "@/lib/auth";
import {
  GenerateProductContextualizationImageRequest,
  SaveProductContextualizationRequest,
} from "@/types/product-contextualization";
import { SuggestProductPhotoshootPromptRequest } from "@/types/product-photoshoot";

const SUGGEST_PROMPT = `
You are an expert creative assistant for product marketing imagery. Your task is to describe a detailed and creative scene that will be used by an advanced image generation model to create a new, compelling context for the provided product.

Focus on suggesting a scene that highlights the product's use case or creates a desirable lifestyle association. Consider the following elements:

Environment: A modern kitchen, a serene spa, a bustling city street, a cozy living room, or a professional office setting
Lighting: Bright and airy, moody and atmospheric, warm and inviting, or crisp and clean
Composition: Place the product as the focal point, integrate it naturally into the scene, or use depth of field to emphasize it
Props and Styling: Complementary objects that tell a story, textures that evoke a feeling, or colors that match a brand identity
Overall Mood/Atmosphere: Aspirational, relatable, practical, luxurious, minimalist, or vibrant
Do not describe the product itself. The output should be a single, coherent paragraph that can be directly used as a text prompt for image generation. Be specific and imaginative. For example, instead of "a kitchen scene," suggest "A bright, modern kitchen with white marble countertops and a subway tile backsplash. A bowl of fresh lemons sits next to the product, and a basil plant is on the windowsill, with soft morning light streaming in."
`;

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

export async function suggestPromptAction(
  dto: SuggestProductPhotoshootPromptRequest
) {
  return api.productPhotoshoot.suggestPrompt({
    ...dto,
    gemini_prompt: SUGGEST_PROMPT,
  });
}

export async function listResultsAction() {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productContextualization.list(session.metadata.activeTeamId);
}

export async function getProductCtxAction(ctxId: string) {
  const session = await auth();
  if (!session?.metadata?.activeTeamId) {
    throw new Error("No active team found");
  }
  return api.productContextualization.getById(
    session.metadata.activeTeamId,
    ctxId
  );
}
