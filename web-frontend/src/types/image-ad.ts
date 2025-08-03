export interface ImageAd {
  id: string;
  templateId: string;
  adCopy: {
    headline: string;
    body: string;
    cta: string;
  };
  image: string;
  createdAt: Date;
  updatedAt: Date;
}
