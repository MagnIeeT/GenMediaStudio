export interface GenerateImageRequest {
  prompt: string;
  model: "imagen4" | "imagen4-ultra" | "imagen-fast";
  number_of_images?: number;
  aspect_ratio?: "1:1" | "3:4" | "4:3" | "9:16" | "16:9";
  negative_prompt?: string;
  person_generation?: "dont_allow" | "allow_adult" | "allow_all";
  safety_filter_level?:
    | "block_low_and_above"
    | "block_medium_and_above"
    | "block_only_high"
    | "block_none";
  add_watermark?: boolean;
  output_mime_type?: "image/png" | "image/jpeg";
  seed?: number;
}

export interface InteractRequest {
  query: string;
}
