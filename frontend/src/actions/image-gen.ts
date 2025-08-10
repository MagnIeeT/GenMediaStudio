"use server";

import ApiService from "@/lib/api";
import {
  GenerateImageDto,
  GenerateImageResponse,
  generateImageSchema,
} from "@/types/image-gen";

export async function generateImageAction(
  dto: GenerateImageDto
): Promise<GenerateImageResponse | null> {
  const validated = generateImageSchema.safeParse(dto);
  if (!validated.success) {
    throw new Error("Invalid input");
  }

  const api = new ApiService();
  return api.images.generate(validated.data);
}
