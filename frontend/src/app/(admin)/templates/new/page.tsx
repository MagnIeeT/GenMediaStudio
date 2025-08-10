import EditorLoader from "@/components/templates/editor-loader";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Create Template",
};

export default function Page() {
  return (
    <>
      <EditorLoader />
    </>
  );
}
