"use client";

import { Template } from "@/types/template";
import dynamic from "next/dynamic";

const TemplatePreview = dynamic(
  () => import("@/components/templates/template-preview"),
  {
    ssr: false,
  }
);

export default function TemplatePreviewLoader({
  template,
}: {
  template: Template;
}) {
  return <TemplatePreview template={template} />;
}
