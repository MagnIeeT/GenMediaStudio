export interface Scene {
  scene_id?: string;
  video_prompt: string;
  image_prompt: string;
  audio_narration: string;
  music_description: string;
  generated_image?: {
    gcs_uri: string;
    signed_url: string;
  };
}

export interface SceneGenerationRequest {
  ad_description: string;
  number_of_scenes: number;
  theme: string;
  gemini_model?: string;
  system_prompt?: string;
  aspect_ratio?: string;
  generate_image?: boolean;
}

export interface SceneGenerationResponse {
  scenes: Scene[];
}

export interface AdVideoGenerationRequest {
  scenes: Scene[];
  model: string;
}

export interface AdVideoSceneResponse {
  scene_id: string;
  video_job_id?: string;
  audio_job_id?: string;
  text_to_speech_job_id?: string;
}

export interface AdVideoGenerationResponse {
  ad_id: string;
  scene_responses: AdVideoSceneResponse[];
}

export interface AdVideoJob {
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

export interface AdAudioJob {
  id: string;
  state: string;
  gcs_uri: string;
  signed_url: string;
}

export interface AdVideoStatusResponse {
  scene_id: string;
  video_job?: AdVideoJob;
  music_job?: AdAudioJob;
  narration_job?: AdAudioJob;
}

export interface FinalizeAdVideoRequest {
  video_gcs_uris: string[];
  transition: string;
  transition_duration: number;
}

export interface FinalizeAdVideoResponse {
  id: string;
  timestamp: string;
  stitched_video_uri: string;
  stitched_video_url: string;
  input_video_uris: string[];
  input_video_urls: string[];
  transition?: string;
  transition_duration?: number;
}
