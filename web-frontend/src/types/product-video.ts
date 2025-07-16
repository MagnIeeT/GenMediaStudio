import { PersonGeneration } from "./common";

export interface GenerateProductVideoRequest {
  prompt: string;
  model?: string;
  aspect_ratio?: string;
  number_of_videos?: number;
  duration_seconds?: number;
  person_generation?: PersonGeneration;
  generate_audio?: boolean;
  input_image_base64?: string;
  input_image_gcs_uri?: string;
  input_image_mime_type?: string;
}

export interface VideoJob {
  id: string;
  prompt: string;
  operation_id: string;
  output_gcs_bucket: string;
  output_uri: string;
  input_image_gcs_uri: string;
  status: string;
  created_at: string;
  updated_at: string;
  signed_url: string;
  input_image_url: string;
}

export type GenerateProductVideoResponse = VideoJob;

export interface ListProductVideosResponse {
  jobs: VideoJob[];
  next_page_token: string;
}
