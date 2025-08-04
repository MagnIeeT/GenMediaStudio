import { PhotoshootForm } from "@/components/photoshoot/photoshoot-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Model Photoshoot",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Model Photoshoot"
        description="Generate a new photoshoot of a model."
      />
      <PhotoshootForm mode="model" />
    </>
  );
}
