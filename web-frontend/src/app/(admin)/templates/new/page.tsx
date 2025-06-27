import EditorLoader from "@/components/templates/editor-loader";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Create Template",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Create Template"
        description="Create a new template to guide your AI generations, ensuring consistent style and content."
      />
      <EditorLoader />
    </>
  );
}
