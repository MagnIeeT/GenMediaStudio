import {
  PersonGeneration,
  RequestImage,
  ResponseImage,
  SafetySetting,
} from "./common";

export type GenerateVtonRequest = {
  person_image: RequestImage;
  product_image: RequestImage;
  sample_count?: number;
  base_steps?: number;
  seed?: number;
  safety_setting?: SafetySetting;
  person_generation?: PersonGeneration;
  add_watermark?: boolean;
};

export type GenerateVtonResponse = {
  original_person_image: ResponseImage;
  original_product_image: ResponseImage;
  generated_images: ResponseImage[];
};

export type SaveVtonRequest = {
  name: string;
  generated_image_uri: string;
  person_image_uri: string;
  product_image_uri: string;
  original_generation_params?: {
    sample_count?: number;
    base_steps?: number;
    safety_setting?: SafetySetting;
  };
};

export type Vton = {
  id: string;
  name: string;
  generated_image: ResponseImage;
  person_image: ResponseImage;
  product_image: ResponseImage;
  original_generation_params: {
    sample_count: number;
    base_steps: number;
    safety_setting: SafetySetting;
  };
  created_at: string;
};
