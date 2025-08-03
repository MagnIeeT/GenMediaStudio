"use client";

import { getTemplate } from "@/actions/template";
import TemplatePreviewLoader from "@/components/templates/template-preview-loader";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Textarea } from "@/components/ui/textarea";
import { useImageAdsStore } from "@/store/image-ads";
import { trpc } from "@/trpc/client";
import { Product } from "@/types/products";
import { Template } from "@/types/template";
import { Sparkles } from "lucide-react";
import { useEffect, useState } from "react";

export function AddContentTab() {
  const { template: templateId } = useImageAdsStore();
  const [template, setTemplate] = useState<Template | null>(null);
  const [imageSource, setImageSource] = useState("generate-new");
  const { data: products, isLoading: isLoadingProducts } =
    trpc.products.list.useQuery();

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
            <RadioGroup
              className="flex"
              defaultValue="generate-new"
              onValueChange={setImageSource}
              value={imageSource}
            >
              <div className="flex items-center space-x-2">
                <RadioGroupItem value="generate-new" id="generate-new" />
                <Label htmlFor="generate-new">Generate New</Label>
              </div>
              <div className="flex items-center space-x-2">
                <RadioGroupItem value="use-existing" id="use-existing" />
                <Label htmlFor="use-existing">Use Existing</Label>
              </div>
            </RadioGroup>
            {imageSource === "generate-new" && (
              <Textarea placeholder="Enter a prompt to generate an image" />
            )}
            {imageSource === "use-existing" && (
              <div>
                {isLoadingProducts && <p>Loading products...</p>}
                <div className="grid grid-cols-3 gap-4">
                  {products?.map((product: Product) => (
                    <div key={product.id} className="cursor-pointer">
                      <img
                        src={product.image.signed_url}
                        alt={product.name}
                        className="w-full h-auto rounded-md"
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}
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
