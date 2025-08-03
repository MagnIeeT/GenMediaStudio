"use client";

import TemplatePreviewLoader from "@/components/templates/template-preview-loader";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { ImageAd } from "@/types/image-ad";
import { Template } from "@/types/template";
import Konva from "konva";
import { Download } from "lucide-react";
import { useRef } from "react";

export function ImageAdCard({
  ad,
  template: _template,
}: {
  ad: ImageAd;
  template: Template | null;
}) {
  const stageRef = useRef<Konva.Stage>(null);
  if (!_template) return null;
  const template = {
    ..._template,
    elements: _template.elements.map((el) => {
      if (el.placeholderType === "headline") {
        return { ...el, text: ad.adCopy.headline || el.text };
      }
      if (el.placeholderType === "body") {
        return { ...el, text: ad.adCopy.body || el.text };
      }
      if (el.placeholderType === "cta") {
        return { ...el, text: ad.adCopy.cta || el.text };
      }
      if (el.placeholderType === "image") {
        return { ...el, src: ad.image || el.src };
      }
      return el;
    }),
  };

  function handleDownload() {
    if (!stageRef.current) return;
    const dataURL = stageRef.current.toDataURL({
      mimeType: "image/png",
      quality: 1,
      pixelRatio: 3,
    });
    const link = document.createElement("a");
    link.download = `${ad.adCopy.headline}.png`;
    link.href = dataURL;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  }

  return (
    <Card className="pb-0">
      <CardHeader className="flex justify-between">
        <div className="flex flex-col gap-1">
          <CardTitle>{ad.adCopy.headline}</CardTitle>
          <CardDescription>{ad.createdAt.toLocaleString()}</CardDescription>
        </div>
        <Button variant="ghost" size="icon" onClick={handleDownload}>
          <Download />
        </Button>
      </CardHeader>
      <CardContent className="px-0">
        <div className="aspect-square bg-gray-200 rounded-b-sm overflow-hidden">
          <TemplatePreviewLoader template={template} stageRef={stageRef} />
        </div>
      </CardContent>
    </Card>
  );
}
