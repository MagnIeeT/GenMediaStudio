import { TitleBar } from "@/components/title-bar";
import VtonForm from "@/components/vton/vton-form";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Virtual Try-on",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Virtual Try-on"
        description="Generate a new clothing product virtual try-on image."
      />
      <VtonForm />
    </>
  );
}
