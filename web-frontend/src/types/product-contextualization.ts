export type ProductImage = {
  base64?: string | null;
  gcs_uri?: string | null;
  mime_type: string;
};

export type GenerateProductContextualizationImageRequest = {
  prompt: string;
  product_images: ProductImage[];
  product_description?: string;
  enhance_prompt?: boolean;
  base_steps?: number;
  sample_count?: number;
  seed?: number | null;
  safety_setting?: string;
  person_generation?: string;
  add_watermark?: boolean;
};

export type GeneratedImage = {
  gcs_uri: string;
  signed_url: string;
};

export type InputImage = {
  gcs_uri: string;
  signed_url: string;
};

export type GenerateProductContextualizationImageResponse = {
  generated_images: GeneratedImage[];
  input_images: InputImage[];
};

export type SaveProductContextualizationRequest = {
  name: string;
  generated_image_uri: string;
  input_product_images_uris: string[];
  prompt: string;
  product_description?: string;
  enhance_prompt?: boolean;
  base_steps?: number;
  sample_count?: number;
  seed?: number;
  safety_setting?: string;
  person_generation?: string;
  add_watermark?: boolean;
};

export type SavedProductContextualization = {
  id: string;
  name: string;
  generated_image_uri: string;
  input_product_images_uris: string[];
  prompt: string;
  product_description: string;
  enhance_prompt: boolean;
  base_steps: number;
  sample_count: number;
  seed: number;
  safety_setting: string;
  person_generation: string;
  add_watermark: boolean;
  created_at: string;
};

export type ProductContextualization = {
  id: string;
  name: string;
  generated_image: {
    gcs_uri: string;
    signed_uri: string;
  };
  input_product_images: {
    gcs_uri: string;
    signed_uri: string;
  }[];
  prompt: string;
  product_description: string;
  enhance_prompt: boolean;
  base_steps: number;
  sample_count: number;
  seed: number;
  safety_setting: string;
  person_generation: string;
  add_watermark: boolean;
  created_at: string;
};

export type GetProductContextualizationsResponse = {
  product_contextualizations: ProductContextualization[];
};

// Based on the photoshoot one, we might need a type for the prebuilt products
export type PrebuiltProduct = {
  id: string;
  name: string;
  prompt: string;
  image: {
    gcs_uri: string;
    signed_uri: string;
  };
  aspect_ratio: string;
  created_at: string;
};
