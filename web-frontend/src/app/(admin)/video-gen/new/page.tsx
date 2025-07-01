import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Generate Video",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Generate Video"
        description="Generate a new video using a template or from scratch."
      />
    </>
  );
}
