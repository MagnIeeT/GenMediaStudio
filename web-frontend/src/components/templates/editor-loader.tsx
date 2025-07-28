"use client";

import { Template } from "@/types/template";
import dynamic from "next/dynamic";

const Editor = dynamic(() => import("@/components/templates/editor"), {
  ssr: false,
});

export default function EditorLoader({ template }: { template?: Template }) {
  return <Editor template={template} />;
}
