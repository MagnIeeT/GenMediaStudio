import VideoAdsForm from "@/components/ads/video-ads-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Generate Video Ad",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Generate Video Ad"
        description="Generate a new video ad with a few prompts and number of scenes."
      />
      <VideoAdsForm />
    </>
  );
}
