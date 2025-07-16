interface VtonImage {
  base64?: string;
  gcs_uri?: string;
  mime_type: string;
}

export type GenerateVtonRequest = {
  person_image: VtonImage;
  product_image: VtonImage;
  sample_count?: number;
  base_steps?: number;
  seed?: number;
  safety_setting?:
    | "block_medium_and_above"
    | "block_low_and_above"
    | "block_only_high"
    | "block_none";
  person_generation?: "dont_allow" | "allow_adult" | "allow_all";
  add_watermark?: boolean;
};

export type GenerateVtonResponse = {
  original_person_image: {
    gcs_uri: string;
    signed_url: string;
  };
  original_product_image: {
    gcs_uri: string;
    signed_url: string;
  };
  generated_images: {
    gcs_uri: string;
    signed_url: string;
  }[];
};

export type SaveVtonRequest = {
  name: string;
  generated_image_uri: string;
  person_image_uri: string;
  product_image_uri: string;
  original_generation_params?: {
    sample_count?: number;
    base_steps?: number;
    safety_setting?: string;
  };
};

export type Vton = {
  id: string;
  name: string;
  generated_image: {
    gcs_uri: string;
    signed_url: string;
  };
  person_image: {
    gcs_uri: string;
    signed_url: string;
  };
  product_image: {
    gcs_uri: string;
    signed_url: string;
  };
  original_generation_params: {
    sample_count: number;
    base_steps: number;
    safety_setting: string;
  };
  created_at: string;
};
