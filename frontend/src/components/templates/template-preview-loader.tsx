"use client";

import { Template } from "@/types/template";
import Konva from "konva";
import dynamic from "next/dynamic";
import { RefObject } from "react";

const TemplatePreview = dynamic(
  () => import("@/components/templates/template-preview"),
  {
    ssr: false,
  }
);

export default function TemplatePreviewLoader({
  template,
  stageRef,
}: {
  template: Template;
  stageRef?: RefObject<Konva.Stage | null>;
}) {
  return <TemplatePreview template={template} stageRef={stageRef} />;
}
