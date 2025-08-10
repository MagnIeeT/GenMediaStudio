// Endpoint 1: Generate Product Photoshoot Image
export interface GenerateProductPhotoshootImageRequest {
  input_image_gcs_uri: string;
  prompt: string;
  number_of_images?: number;
  aspect_ratio?: string;
  operation_mode?: string;
  output_mime_type?: string;
}

export interface GeneratedImage {
  gcs_uri: string;
  signed_url: string;
}

export interface GenerateProductPhotoshootImageResponse {
  input_image_gcs_uri: string;
  generated_images: GeneratedImage[];
  prompt_used: string;
}

// Endpoint 2: Suggest Product Photoshoot Prompt
export interface SuggestProductPhotoshootPromptRequest {
  image_base64?: string;
  image_gcs_uri?: string;
  mime_type: string;
  gemini_prompt?: string;
}

export interface SuggestProductPhotoshootPromptResponse {
  input_image_gcs_uri: string;
  suggested_prompt: string;
}

// Endpoint 3: Save a Product Photoshoot Result
export interface SaveProductPhotoshootResultRequest {
  name: string;
  generated_image_uri: string;
  input_product_image_uri: string;
  prompt_used: string;
  aspect_ratio: string;
  output_mime_type: string;
}

export interface SaveProductPhotoshootResultResponse {
  success: boolean;
  payload: {
    id: string;
  };
}

// Endpoint 4: Get Saved Product Photoshoot Results
export interface SavedProductPhotoshootResult {
  id: string;
  name: string;
  generated_image: {
    gcs_uri: string;
    signed_url: string;
  };
  input_product_image: {
    gcs_uri: string;
    signed_url: string;
  };
  prompt_used: string;
  aspect_ratio: string;
  output_mime_type: string;
  created_at: string;
}

export interface GetSavedProductPhotoshootResultsResponse {
  product_photoshoots: SavedProductPhotoshootResult[];
}

export type PhotoshootMode = "model" | "product";
