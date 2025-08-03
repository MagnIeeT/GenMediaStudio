"use client";

import { getTemplate } from "@/actions/template";
import TemplatePreviewLoader from "@/components/templates/template-preview-loader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Textarea } from "@/components/ui/textarea";
import { useImageAdsStore } from "@/store/image-ads";
import { Template } from "@/types/template";
import { Sparkles } from "lucide-react";
import { useEffect, useState } from "react";

export function AddContentTab() {
  const { template: templateId } = useImageAdsStore();
  const [template, setTemplate] = useState<Template | null>(null);

  useEffect(() => {
    if (templateId) {
      getTemplate(templateId).then(setTemplate);
    }
  }, [templateId]);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
      <div>
        <h4 className="text-xl font-semibold mb-4">Live Preview</h4>
        <div className="relative mt-2 aspect-square bg-gray-200">
          {template && <TemplatePreviewLoader template={template} />}
        </div>
      </div>
      <div>
        <h4 className="text-xl font-semibold mb-4">Controls</h4>
        <div className="space-y-6 mt-2">
          <div className="space-y-3">
            <Label>Product Image</Label>
            <RadioGroup className="flex" defaultValue="generate-new">
              <div className="flex items-center space-x-2">
                <RadioGroupItem value="generate-new" id="generate-new" />
                <Label htmlFor="generate-new">Generate New</Label>
              </div>
              <div className="flex items-center space-x-2">
                <RadioGroupItem value="use-existing" id="use-existing" />
                <Label htmlFor="use-existing">Use Existing</Label>
              </div>
            </RadioGroup>
          </div>
          <div className="space-y-3">
            <Label>Ad Copy</Label>
            <Input type="text" placeholder="Headline" />
            <Textarea rows={3} placeholder="Body Text" />
            <Input type="text" placeholder="Call to Action" />
          </div>
          <Button className="w-full">
            <Sparkles className="w-4 h-4 mr-2" /> Generate Ad
          </Button>
        </div>
      </div>
    </div>
  );
}
