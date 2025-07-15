import { ProductVideoForm } from "@/components/product-video/product-video-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Product Video",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Product Video"
        description="Generate a new video of a product."
      />
      <ProductVideoForm />
    </>
  );
}
