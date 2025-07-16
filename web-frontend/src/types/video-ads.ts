export interface Scene {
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
