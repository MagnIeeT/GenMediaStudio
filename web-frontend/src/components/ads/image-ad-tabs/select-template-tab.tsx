"use client";

import { getTemplates } from "@/actions/template";
import TemplatePreviewLoader from "@/components/templates/template-preview-loader";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { useImageAdsStore } from "@/store/image-ads";
import { Template } from "@/types/template";
import { useEffect, useState } from "react";

export function SelectTemplateTab() {
  const { setActiveTab, setTemplate } = useImageAdsStore();
  const [templates, setTemplates] = useState<Template[]>([]);

  useEffect(() => {
    getTemplates().then(setTemplates);
  }, []);

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
      {templates.map((template) => (
        <Card
          key={template.id}
          className="cursor-pointer pb-0 overflow-hidden"
          onClick={() => {
            setTemplate(template.id);
            setActiveTab("add-content");
          }}
        >
          <CardHeader>
            <CardTitle>{template.name}</CardTitle>
            <CardDescription>
              {template.createdAt.toLocaleString()}
            </CardDescription>
          </CardHeader>
          <CardContent className="px-0">
            <div className="aspect-square bg-gray-200">
              <TemplatePreviewLoader template={template} />
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}
