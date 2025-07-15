export type GenerateProductVideoRequest = {
  input_image_gcs_uri: string;
  prompt: string;
};

export type GenerateProductVideoResponse = {
  generated_video: {
    gcs_uri: string;
    signed_url: string;
  };
};

export type GeneratedVideo = GenerateProductVideoResponse["generated_video"];
