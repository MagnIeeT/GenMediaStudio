import ImageGenForm from "@/components/image-gen/image-gen-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Generate Image",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Generate Image"
        description="Generate a new image using a template or from scratch."
      />
      <ImageGenForm />
    </>
  );
}
