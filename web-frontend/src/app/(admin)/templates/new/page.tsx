import Editor from "@/components/templates/editor";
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
      <Editor />
    </>
  );
}
