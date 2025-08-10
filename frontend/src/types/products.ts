export interface Product {
  id?: string;
  name: string;
  prompt: string;
  image: {
    gcs_uri?: string;
    signed_url: string;
  };
  aspect_ratio: string;
  created_at?: string;
}
