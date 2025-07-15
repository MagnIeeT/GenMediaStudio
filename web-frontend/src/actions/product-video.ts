"use server";

import { api } from "@/lib/api";
import { GenerateProductVideoRequest } from "@/types/product-video";

export async function generateProductVideoAction(
  dto: GenerateProductVideoRequest
) {
  return api.productVideo.generateVideo(dto);
}
