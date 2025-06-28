import { z } from "zod/v4";

export const generateImageSchema = z.object({
  prompt: z.string().min(1, { message: "Prompt cannot be empty." }),
  model: z.enum(["imagen4", "imagen4-ultra", "imagen-fast"]),
  number_of_images: z.number().min(1).max(4).optional(),
  aspect_ratio: z.enum(["1:1", "3:4", "4:3", "9:16", "16:9"]).optional(),
  negative_prompt: z.string().optional(),
  person_generation: z
    .enum(["dont_allow", "allow_adult", "allow_all"])
    .optional(),
  safety_filter_level: z
    .enum([
      "block_low_and_above",
      "block_medium_and_above",
      "block_only_high",
      "block_none",
    ])
    .optional(),
  add_watermark: z.boolean().optional(),
  output_mime_type: z.enum(["image/png", "image/jpeg"]).optional(),
  seed: z.number().optional(),
});

export type GenerateImageDto = z.infer<typeof generateImageSchema>;

export interface GenerateImageResponse {
  generated_images: {
    image_url: string;
    gcs_uri: string;
    signed_url: string;
  }[];
}
