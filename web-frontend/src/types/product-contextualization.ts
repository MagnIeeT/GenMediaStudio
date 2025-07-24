import {
  PersonGeneration,
  RequestImage,
  ResponseImage,
  SafetySetting,
} from "./common";

export type GenerateProductContextualizationImageRequest = {
  prompt: string;
  product_images: RequestImage[];
  product_description?: string;
  enhance_prompt?: boolean;
  base_steps?: number;
  sample_count?: number;
  seed?: number | null;
  safety_setting?: SafetySetting;
  person_generation?: PersonGeneration;
  add_watermark?: boolean;
};

export type GenerateProductContextualizationImageResponse = {
  generated_images: ResponseImage[];
  input_images: ResponseImage[];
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
  safety_setting?: SafetySetting;
  person_generation?: PersonGeneration;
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
  safety_setting: SafetySetting;
  person_generation: PersonGeneration;
  add_watermark: boolean;
  created_at: string;
};

export type ProductContextualization = {
  id: string;
  name: string;
  generated_image: ResponseImage;
  input_product_images: ResponseImage[];
  prompt: string;
  product_description: string;
  enhance_prompt: boolean;
  base_steps: number;
  sample_count: number;
  seed: number;
  safety_setting: SafetySetting;
  person_generation: PersonGeneration;
  add_watermark: boolean;
  aspect_ratio: string;
  created_at: string;
};

export type GetProductContextualizationsResponse = {
  product_contextualizations: ProductContextualization[];
};

export type PrebuiltProduct = {
  id: string;
  name: string;
  prompt: string;
  image: ResponseImage;
  aspect_ratio: string;
  created_at: string;
};
