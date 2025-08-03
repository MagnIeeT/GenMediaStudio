import { ImageAdWorkflow } from "@/components/ads/image-ad-workflow";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Create Image Ad",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Generate Image Ad"
        description="Create a new image ad in two simple steps."
      />
      <ImageAdWorkflow />
    </>
  );
}
