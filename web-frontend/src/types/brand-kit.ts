import { z } from "zod/v4";

export const brandKitSchema = z.object({
  name: z.string(),
  colors: z.object({
    primary_color: z.string(),
    secondary_color: z.string(),
    accent_color: z.string(),
  }),
  logo_set: z.object({
    primary_logo: z.any(),
    secondary_logo: z.any(),
  }),
  font_family: z.string(),
  web_source: z.string().optional(),
});

export interface BrandKit {
  id: string;
  name: string;
  colors: {
    primary_color: string;
    secondary_color: string;
    accent_color: string;
  };
  logo_set: {
    primary_logo: string;
    secondary_logo: string;
  };
  font_family: string;
  web_source?: string;
}
