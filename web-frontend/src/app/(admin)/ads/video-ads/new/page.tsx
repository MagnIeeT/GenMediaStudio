import { VideoAdWorkflow } from "@/components/ads/video-ad-workflow";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Generate Video Ad",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Generate Video Ad"
        description="Create a new video ad in three simple steps."
      />
      <VideoAdWorkflow />
    </>
  );
}
