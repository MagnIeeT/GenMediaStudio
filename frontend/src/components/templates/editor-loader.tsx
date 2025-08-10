"use client";

import { Template } from "@/types/template";
import dynamic from "next/dynamic";

const Editor = dynamic(() => import("@/components/templates/editor"), {
  ssr: false,
});

export default function EditorLoader({
  id,
  template,
}: {
  id?: string;
  template?: Template;
}) {
  return <Editor id={id} template={template} />;
}
