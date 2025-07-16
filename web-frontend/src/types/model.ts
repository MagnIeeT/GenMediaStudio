import { z } from "zod/v4";

export const saveModelSchema = z.object({
  name: z.string(),
  prompt: z.string(),
  image: z.object({
    gcs_uri: z.string(),
    signed_url: z.string(),
  }),
  aspect_ratio: z.string(),
});

export type SaveModelRequest = z.infer<typeof saveModelSchema>;

export interface SavedModel extends SaveModelRequest {
  id: string;
  created_at: string;
}

export interface GetSavedModelsResponse {
  models: SavedModel[];
}
