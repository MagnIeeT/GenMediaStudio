import ImageGenForm from "@/components/models/new-model-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Add Model",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Model"
        description="Create a new virtual model by defining their appearance and style. Your model can then be used in photoshoots and ad campaigns."
      />
      <ImageGenForm />
    </>
  );
}
