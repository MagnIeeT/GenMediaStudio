import { PhotoshootForm } from "@/components/photoshoot/photoshoot-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Product Photoshoot",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Product Photoshoot"
        description="Generate a new photoshoot of a product."
      />
      <PhotoshootForm />
    </>
  );
}
