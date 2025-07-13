export interface BrandKit {
  id: string;
  name: string;
  colors: {
    primary_color: string;
    secondary_color: string;
    accent_color: string;
  };
  logo_set: {
    horizontal_dark: string;
    horizontal_light: string;
    vertical_dark: string;
    vertical_light: string;
    square_dark: string;
    square_light: string;
  };
  font_family: string;
  web_source?: string;
}
