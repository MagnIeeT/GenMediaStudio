export interface VtonImage {
  base64?: string;
  gcs_uri?: string;
  mime_type: string;
}

export interface VtonDto {
  person_image: VtonImage;
  product_image: VtonImage;
  sample_count?: number;
  base_steps?: number;
  seed?: number;
  safety_setting?: string;
  person_generation?: string;
  add_watermark?: boolean;
}

export interface VtonResponse {
  original_person_image?: {
    gcs_uri: string;
    signed_url: string;
  };
  original_product_image?: {
    gcs_uri: string;
    signed_url: string;
  };
  generated_images: {
    gcs_uri: string;
    signed_url: string;
  }[];
}
