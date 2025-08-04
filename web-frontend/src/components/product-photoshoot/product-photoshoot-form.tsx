"use client";

import {
  generateImageAction,
  savePhotoshootAction,
} from "@/actions/product-photoshoot";
import SuggestPromptBtn from "@/components/product-photoshoot/suggest-prompt-btn";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { FileUploader } from "@/components/ui/file-uploader";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Textarea } from "@/components/ui/textarea";
import prebuiltModels from "@/data/prebuilt_input_models_vton.json";
import prebuiltProducts from "@/data/prebuilt_input_products_photoshoot.json";
import { cn } from "@/lib/utils";
import {
  GenerateProductPhotoshootImageResponse,
  PhotoshootMode,
} from "@/types/product-photoshoot";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod/v4";

const baseSchema = z.object({
  name: z.string().min(1, "Please enter a name for the photoshoot."),
  prompt: z.string().min(1, {
    message: "Please enter a prompt for the background.",
  }),
  aspect_ratio: z.string(),
});

export const photoshootFormSchema = z
  .discriminatedUnion("product_source", [
    z.object({
      product_source: z.literal("sample"),
      input_image_gcs_uri: z.string().min(1, {
        message: "Please select a product.",
      }),
    }),
    z.object({
      product_source: z.literal("upload"),
      product_image: z.string().min(1, {
        message: "Please upload a product image.",
      }),
    }),
  ])
  .and(baseSchema);

export type PhotoshootFormSchema = z.infer<typeof photoshootFormSchema>;

const randomModels = [
  ...[...prebuiltModels.models].slice(0, 8),
  ...[...prebuiltModels.models].slice(24, 32),
];

export function PhotoshootForm({
  mode = "product",
}: {
  mode?: PhotoshootMode;
}) {
  const router = useRouter();
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [generationRequest, setGenerationRequest] =
    useState<GenerateProductPhotoshootImageResponse | null>(null);
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [suggestedGcsUri, setSuggestedGcsUri] = useState<string | null>(null);

  const form = useForm<z.infer<typeof photoshootFormSchema>>({
    resolver: zodResolver(photoshootFormSchema),
    defaultValues: {
      name: "",
      prompt: "",
      aspect_ratio: "1:1",
      product_source: "sample",
    },
  });

  const productSource = form.watch("product_source");

  async function onSubmit(values: PhotoshootFormSchema) {
    if (!suggestedGcsUri) {
      toast.error("Please suggest a prompt first.");
      return;
    }

    setIsGenerating(true);

    try {
      const result = await generateImageAction({
        prompt: values.prompt,
        input_image_gcs_uri: suggestedGcsUri,
        number_of_images: 2,
        aspect_ratio: form.getValues("aspect_ratio"),
        operation_mode: mode === "model" ? "outpaint" : "background_swap",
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
        await savePhotoshootAction({
          name: form.getValues("name"),
          prompt_used: generationRequest.prompt_used,
          generated_image_uri: selectedImage,
          input_product_image_uri: generationRequest.input_image_gcs_uri,
          aspect_ratio: form.getValues("aspect_ratio"),
          output_mime_type: "image/png",
        });
        setIsDialogOpen(false);
        form.reset();
        router.push("/catalog/photoshoot");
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
                className={cn("overflow-hidden cursor-pointer py-0", {
                  "border-selected": selectedImage === image.gcs_uri,
                })}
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
                  <Input placeholder="My Photoshoot" {...field} />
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
                <FormLabel>{mode === "model" ? "Model" : "Product"}</FormLabel>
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
                        Sample {mode === "model" ? "models" : "products"}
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
          {productSource === "sample" &&
            (mode === "product" ? (
              <FormField
                control={form.control}
                name="input_image_gcs_uri"
                render={({ field }) => (
                  <FormItem>
                    <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4">
                      {prebuiltProducts.products.map((product, index) => (
                        <div key={index}>
                          <Card
                            className={cn(
                              "cursor-pointer py-0 overflow-hidden",
                              field.value === product.image.gcs_uri
                                ? "border-selected"
                                : "opacity-50"
                            )}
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
            ) : (
              <FormField
                control={form.control}
                name="input_image_gcs_uri"
                render={({ field }) => (
                  <FormItem>
                    <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4">
                      {randomModels.map((model, index) => (
                        <div key={index}>
                          <Card
                            className={cn(
                              "cursor-pointer py-0 overflow-hidden",
                              field.value === model.image.gcs_uri
                                ? "border-selected"
                                : "opacity-50"
                            )}
                            onClick={() => {
                              field.onChange(model.image.gcs_uri);
                              form.setValue("product_image", "");
                            }}
                          >
                            <div className="relative aspect-square">
                              <Image
                                src={model.image.signed_url}
                                alt={model.name}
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
            ))}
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
                        form.setValue("input_image_gcs_uri", "");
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
                  <FormLabel>
                    {mode === "model" ? "Prompt" : "Background Prompt"}
                  </FormLabel>
                  <SuggestPromptBtn
                    form={form}
                    mode={mode}
                    onSuggest={(prompt, gcsUri) => {
                      form.setValue("prompt", prompt, { shouldValidate: true });
                      setSuggestedGcsUri(gcsUri);
                    }}
                  />
                </div>
                <FormControl>
                  <Textarea
                    placeholder="A minimalist white studio background..."
                    disabled={!suggestedGcsUri}
                    {...field}
                  />
                </FormControl>
                <FormMessage />
              </FormItem>
            )}
          />
          <Button
            type="submit"
            disabled={
              isGenerating || !form.formState.isValid || !suggestedGcsUri
            }
          >
            {isGenerating ? "Generating..." : "Generate"}
          </Button>
        </form>
      </Form>
    </div>
  );
}
