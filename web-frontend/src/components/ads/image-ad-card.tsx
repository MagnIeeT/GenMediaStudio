"use client";

import TemplatePreviewLoader from "@/components/templates/template-preview-loader";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Template } from "@/types/template";

export function ImageAdCard({
  ad,
}: {
  ad: { template: Template | null } & any;
}) {
  if (!ad.template) return null;
  const template = {
    ...ad.template,
    elements: ad.template.elements.map((el: any) => {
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
  return (
    <Card className="pb-0">
      <CardHeader>
        <CardTitle>{ad.adCopy.headline}</CardTitle>
        <CardDescription>{ad.createdAt.toLocaleString()}</CardDescription>
      </CardHeader>
      <CardContent className="px-0">
        <div className="aspect-square bg-gray-200 rounded-b-sm overflow-hidden">
          <TemplatePreviewLoader template={template} />
        </div>
      </CardContent>
    </Card>
  );
}
