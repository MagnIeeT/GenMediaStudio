"use server";

import { api } from "@/lib/api";
import {
  GenerateProductContextualizationImageRequest,
  SaveProductContextualizationRequest,
} from "@/types/product-contextualization";

export async function generateImageAction(
  dto: GenerateProductContextualizationImageRequest
) {
  return api.productContextualization.generateImage(dto);
}

export async function saveResultAction(
  dto: SaveProductContextualizationRequest
) {
  return api.productContextualization.saveResult(dto);
}
