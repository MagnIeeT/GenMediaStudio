import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Fonts & Styling",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Fonts & Styling"
        description="The fonts and styling section includes the typography used in the application, such as font families, sizes, weights, and line heights. It also includes styling guidelines for headings, paragraphs, and other text elements."
      />
    </>
  );
}
