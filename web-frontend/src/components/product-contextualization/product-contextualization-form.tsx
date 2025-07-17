"use client";

import { FileUploader } from "@/components/ui/file-uploader";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";

import {
  generateImageAction,
  saveResultAction,
} from "@/actions/product-contextualization";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import prebuiltProducts from "@/data/prebuilt_input_products_recontextualization.json";
import { getMimeTypeFromUri, processDataURL } from "@/lib/utils";
import { GenerateProductContextualizationImageResponse } from "@/types/product-contextualization";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState } from "react";
import SuggestPromptBtn from "./suggest-prompt-btn";

export const productContextualizationFormSchema = z
  .discriminatedUnion("product_source", [
    z.object({
      product_source: z.literal("sample"),
      product_image_gcs_uri: z
        .string()
        .min(1, "Please select a sample product."),
    }),
    z.object({
      product_source: z.literal("upload"),
      product_image: z.string().min(1, "Please upload a product image."),
    }),
  ])
  .and(
    z.object({
      name: z.string().min(1, "Please enter a name for the contextualization."),
      prompt: z.string().min(1, {
        message: "Please enter a prompt for the background.",
      }),
      product_description: z.string().optional(),
      sample_count: z.number(),
    })
  );
export type ProductContextualizationFormSchema = z.infer<
  typeof productContextualizationFormSchema
>;

export function ProductContextualizationForm() {
  const router = useRouter();
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [generationRequest, setGenerationRequest] =
    useState<GenerateProductContextualizationImageResponse | null>(null);
  const [selectedImage, setSelectedImage] = useState<string | null>(null);

  const form = useForm<ProductContextualizationFormSchema>({
    resolver: zodResolver(productContextualizationFormSchema),
    defaultValues: {
      name: "",
      prompt: "",
      product_description: "",
      product_source: "sample",
      sample_count: 2,
    },
  });

  const productSource = form.watch("product_source");

  async function onSubmit(values: ProductContextualizationFormSchema) {
    setIsGenerating(true);

    let product_images;
    if (values.product_source === "sample") {
      const product = prebuiltProducts.products.find(
        (p) => p.image.gcs_uri === values.product_image_gcs_uri
      );

      if (!product) {
        console.error("Selected product not found");
        setIsGenerating(false);
        return;
      }
      product_images = [
        {
          gcs_uri: values.product_image_gcs_uri,
          mime_type: getMimeTypeFromUri(values.product_image_gcs_uri),
        },
      ];
    } else if (values.product_source === "upload") {
      const { mimeType, base64 } = processDataURL(values.product_image);
      product_images = [
        {
          base64,
          mime_type: mimeType,
        },
      ];
    }

    if (!product_images) {
      setIsGenerating(false);
      return;
    }

    try {
      const result = await generateImageAction({
        prompt: values.prompt,
        product_images,
        product_description: values.product_description,
        sample_count: values.sample_count,
      });
      if (result) {
        setGenerationRequest(result);
        setIsDialogOpen(true);
      }
    } catch (error) {
      console.error(error);
    } finally {
      setIsGenerating(false);
    }
  }

  async function handleSave() {
    if (selectedImage && generationRequest) {
      setIsSaving(true);
      try {
        await saveResultAction({
          name: form.getValues("name"),
          prompt: form.getValues("prompt"),
          generated_image_uri: selectedImage,
          input_product_images_uris:
            form.getValues("product_source") === "sample"
              ? [form.getValues("product_image_gcs_uri")]
              : [],
          product_description: form.getValues("product_description"),
          enhance_prompt: true,
          base_steps: 32,
          sample_count: form.getValues("sample_count"),
          seed: 12345,
          safety_setting: "block_medium_and_above",
          person_generation: "allow_adult",
          add_watermark: true,
        });
        setIsDialogOpen(false);
        form.reset();
        router.push("/catalog/ctx");
      } catch (error) {
        console.error(error);
      } finally {
        setIsSaving(false);
      }
    }
  }

  return (
    <div>
      <Dialog open={isDialogOpen} onOpenChange={setIsDialogOpen}>
        <DialogContent className="max-w-4xl">
          <DialogHeader>
            <DialogTitle>Generated Images</DialogTitle>
          </DialogHeader>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
            {generationRequest?.generated_images.map((image, index) => (
              <Card
                key={index}
                className={`overflow-hidden cursor-pointer py-0 ${
                  selectedImage === image.gcs_uri
                    ? "border-4 border-blue-500"
                    : ""
                }`}
                onClick={() => setSelectedImage(image.gcs_uri)}
              >
                <div className="relative aspect-square">
                  <Image
                    src={image.signed_url}
                    alt={`Generated image ${index + 1}`}
                    fill
                    className="object-cover"
                  />
                </div>
              </Card>
            ))}
          </div>
          <DialogFooter>
            <Button
              onClick={() => setIsDialogOpen(false)}
              variant="destructive"
            >
              Close
            </Button>
            <Button onClick={handleSave} disabled={!selectedImage || isSaving}>
              {isSaving ? "Saving..." : "Save Selected Image"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-8">
          <FormField
            control={form.control}
            name="name"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Name</FormLabel>
                <FormControl>
                  <Input placeholder="My Product Scene" {...field} />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="product_source"
            render={({ field }) => (
              <FormItem className="space-y-3">
                <FormLabel>Product</FormLabel>
                <FormControl>
                  <RadioGroup
                    onValueChange={field.onChange}
                    defaultValue={field.value}
                    className="flex items-center space-x-4"
                  >
                    <div className="flex items-center space-x-2">
                      <RadioGroupItem
                        value="sample"
                        id="product_source_sample"
                      />
                      <label
                        htmlFor="product_source_sample"
                        className="font-normal cursor-pointer"
                      >
                        Sample products
                      </label>
                    </div>
                    <div className="flex items-center space-x-2">
                      <RadioGroupItem
                        value="upload"
                        id="product_source_upload"
                      />
                      <label
                        htmlFor="product_source_upload"
                        className="font-normal cursor-pointer"
                      >
                        Upload
                      </label>
                    </div>
                  </RadioGroup>
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          {productSource === "sample" && (
            <FormField
              control={form.control}
              name="product_image_gcs_uri"
              render={({ field }) => (
                <FormItem>
                  <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4">
                    {prebuiltProducts.products.map((product, index) => (
                      <div key={index}>
                        <Card
                          className={`cursor-pointer py-0 overflow-hidden ${
                            field.value === product.image.gcs_uri
                              ? "border-primary opacity-100"
                              : "opacity-50"
                          }`}
                          onClick={() => {
                            field.onChange(product.image.gcs_uri);
                            form.setValue("product_image", "");
                          }}
                        >
                          <div className="relative aspect-square">
                            <Image
                              src={product.image.signed_url}
                              alt={product.name}
                              fill
                              className="object-cover"
                            />
                          </div>
                        </Card>
                      </div>
                    ))}
                  </div>
                  <FormMessage />
                </FormItem>
              )}
            />
          )}
          {productSource === "upload" && (
            <FormField
              control={form.control}
              name="product_image"
              render={({ field }) => (
                <FormItem>
                  <FormControl>
                    <FileUploader
                      onUpload={(base64) => {
                        field.onChange(base64);
                        form.setValue("product_image_gcs_uri", "");
                      }}
                      value={field.value}
                    />
                  </FormControl>
                </FormItem>
              )}
            />
          )}
          <FormField
            control={form.control}
            name="prompt"
            render={({ field }) => (
              <FormItem>
                <div className="flex items-center justify-between">
                  <FormLabel>Scene Prompt</FormLabel>
                  <SuggestPromptBtn form={form} />
                </div>
                <FormControl>
                  <Textarea
                    placeholder="A cozy cafe setting with warm natural light..."
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="product_description"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Product Description (Optional)</FormLabel>
                <FormControl>
                  <Textarea
                    placeholder="A sleek, silver smart coffee mug."
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <Button
            type="submit"
            disabled={isGenerating || !form.formState.isValid}
          >
            {isGenerating ? "Generating..." : "Generate Image"}
          </Button>
        </form>
      </Form>
    </div>
  );
}
