import { getTemplate } from "@/actions/template";
import EditorLoader from "@/components/templates/editor-loader";
import { Metadata } from "next";
import { notFound } from "next/navigation";

export const metadata: Metadata = {
  title: "View Template",
};

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const template = await getTemplate(id);
  if (!template) notFound();

  return (
    <>
      <EditorLoader id={id} template={template} />
    </>
  );
}
