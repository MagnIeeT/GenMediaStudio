import { getTemplate } from "@/actions/template";
import EditorLoader from "@/components/templates/editor-loader";
import { Metadata } from "next";
import { notFound } from "next/navigation";

export const metadata: Metadata = {
  title: "View Template",
};

export default async function Page({ params }: { params: { id: string } }) {
  const template = await getTemplate(params.id);
  if (!template) notFound();

  return (
    <>
      <EditorLoader template={template} />
    </>
  );
}
