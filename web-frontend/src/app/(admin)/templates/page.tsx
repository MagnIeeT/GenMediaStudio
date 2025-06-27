import CreateTemplateBtn from "@/components/templates/create-btn";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Templates",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Templates"
        description="Create templates to guide your AI generations, ensuring consistent style and content."
      />
      <CreateTemplateBtn />
    </>
  );
}
