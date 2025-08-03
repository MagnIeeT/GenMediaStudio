"use client";

import { createImageAd } from "@/actions/image-ad";
import { getTemplate } from "@/actions/template";
import TemplatePreviewLoader from "@/components/templates/template-preview-loader";
import { Button } from "@/components/ui/button";
import { Form } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Textarea } from "@/components/ui/textarea";
import { cn } from "@/lib/utils";
import { useImageAdsStore } from "@/store/image-ads";
import { trpc } from "@/trpc/client";
import { Product } from "@/types/products";
import { Template } from "@/types/template";
import { zodResolver } from "@hookform/resolvers/zod";
import { Save } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { useForm } from "react-hook-form";
import z from "zod";

const formSchema = z.object({
  adCopy: z.object({
    headline: z.string().min(1),
    body: z.string().min(1),
    cta: z.string().min(1),
  }),
});

type FormSchema = z.infer<typeof formSchema>;

export function AddContentTab() {
  const { template: templateId } = useImageAdsStore();
  const [_template, setTemplate] = useState<Template | null>(null);
  const [imageSource, setImageSource] = useState("generate-new");
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const { data: products, isLoading: isLoadingProducts } =
    trpc.products.list.useQuery();
  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      adCopy: {
        headline: "",
        body: "",
        cta: "",
      },
    },
  });
  const formData = form.watch();

  async function onSubmit(data: FormSchema) {
    if (!templateId) return;
    await createImageAd({
      templateId,
      adCopy: data.adCopy,
      image: selectedImage || "",
    });
  }

  useEffect(() => {
    if (templateId) {
      getTemplate(templateId).then(setTemplate);
    }
  }, [templateId]);

  const template = useMemo(() => {
    if (!_template) return null;
    return {
      ..._template,
      elements: _template.elements.map((el) => {
        if (el.placeholderType === "headline") {
          return { ...el, text: formData.adCopy.headline || el.text };
        }
        if (el.placeholderType === "body") {
          return { ...el, text: formData.adCopy.body || el.text };
        }
        if (el.placeholderType === "cta") {
          return { ...el, text: formData.adCopy.cta || el.text };
        }
        if (el.placeholderType === "image") {
          return { ...el, src: selectedImage || el.src };
        }
        return el;
      }),
    };
  }, [_template, formData, selectedImage]);

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
      <div>
        <h4 className="text-xl font-semibold mb-4">Live Preview</h4>
        <div className="relative aspect-square bg-gray-200 rounded-sm overflow-hidden">
          {template && <TemplatePreviewLoader template={template} />}
        </div>
      </div>
      <div>
        <h4 className="text-xl font-semibold mb-4">Controls</h4>
        <Form {...form}>
          <form
            onSubmit={form.handleSubmit(onSubmit)}
            className="space-y-6 mt-2"
          >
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
                      <div
                        key={product.id}
                        className="cursor-pointer"
                        onClick={() =>
                          setSelectedImage(product.image.signed_url)
                        }
                      >
                        {/* eslint-disable @next/next/no-img-element */}
                        <img
                          src={product.image.signed_url}
                          alt={product.name}
                          className={cn("w-full h-auto rounded-md", {
                            "border-blue-500 border-2":
                              selectedImage === product.image.signed_url,
                            "opacity-50":
                              selectedImage !== product.image.signed_url,
                          })}
                        />
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
            <div className="space-y-3">
              <Label>Ad Copy</Label>
              <Input
                type="text"
                placeholder="Headline"
                {...form.register("adCopy.headline")}
              />
              <Textarea
                rows={3}
                placeholder="Body Text"
                {...form.register("adCopy.body")}
              />
              <Input
                type="text"
                placeholder="Call to Action"
                {...form.register("adCopy.cta")}
              />
            </div>
            <Button
              className="w-full"
              disabled={!form.formState.isValid}
              type="submit"
            >
              <Save className="w-4 h-4" /> Save Ad
            </Button>
          </form>
        </Form>
      </div>
    </div>
  );
}
