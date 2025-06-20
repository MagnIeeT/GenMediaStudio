import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Color Palette",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Color Palette"
        description="The color palette is a collection of colors that are used throughout the application. It includes primary, secondary, and accent colors, as well as shades and tints for each color."
      />
    </>
  );
}
