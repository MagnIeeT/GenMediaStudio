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
        title="Add Model"
        description="Add a new model or generate one."
      />
      <ImageGenForm />
    </>
  );
}
