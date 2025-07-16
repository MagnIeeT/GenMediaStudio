export type SafetySetting =
  | "block_medium_and_above"
  | "block_low_and_above"
  | "block_only_high"
  | "block_none";

export type PersonGeneration = "dont_allow" | "allow_adult" | "allow_all";

export interface RequestImage {
  base64?: string;
  gcs_uri?: string;
  mime_type: string;
}

export interface ResponseImage {
  gcs_uri: string;
  signed_url: string;
}
