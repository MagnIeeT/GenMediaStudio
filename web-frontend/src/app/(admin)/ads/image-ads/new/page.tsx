import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Create Image Ads",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Create Image Ads"
        description="Generate image ads for your campaigns."
      />
    </>
  );
}
