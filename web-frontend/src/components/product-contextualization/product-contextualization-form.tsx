"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { generateImageAction } from "@/actions/product-contextualization";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Textarea } from "@/components/ui/textarea";
import prebuiltProducts from "@/data/prebuilt_input_products_recontextualization.json";
import { GeneratedImage } from "@/types/product-contextualization";
import Image from "next/image";
import { useState } from "react";

export const productContextualizationFormSchema = z.object({
  product_image_gcs_uri: z.string().min(1, {
    message: "Please select a product.",
  }),
  prompt: z.string().min(1, {
    message: "Please enter a prompt for the background.",
  }),
  product_description: z.string().optional(),
});
export type ProductContextualizationFormSchema = z.infer<
  typeof productContextualizationFormSchema
>;

export function ProductContextualizationForm() {
  const [generatedImages, setGeneratedImages] = useState<GeneratedImage[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);

  const form = useForm<z.infer<typeof productContextualizationFormSchema>>({
    resolver: zodResolver(productContextualizationFormSchema),
    defaultValues: {
      product_image_gcs_uri: "",
      prompt: "",
      product_description: "",
    },
  });

  async function onSubmit(
    values: z.infer<typeof productContextualizationFormSchema>
  ) {
    setIsGenerating(true);
    setGeneratedImages([]);
    const product = prebuiltProducts.products.find(
      (p) => p.image.gcs_uri === values.product_image_gcs_uri
    );

    if (!product) {
      console.error("Selected product not found");
      setIsGenerating(false);
      return;
    }

    try {
      const result = await generateImageAction({
        prompt: values.prompt,
        product_images: [
          {
            gcs_uri: values.product_image_gcs_uri,
            mime_type: "image/jpeg", // Assuming jpeg for now
          },
        ],
        product_description: values.product_description,
        sample_count: 1,
      });
      if (result) {
        setGeneratedImages(result.generated_images);
      }
    } catch (error) {
      console.error(error);
    } finally {
      setIsGenerating(false);
    }
  }

  return (
    <div>
      <Form {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-8">
          <FormField
            control={form.control}
            name="product_image_gcs_uri"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Product</FormLabel>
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
                        }}
                      >
                        <div className="relative aspect-square">
                          <Image
                            src={product.image.signed_uri}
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
          <FormField
            control={form.control}
            name="prompt"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Scene Prompt</FormLabel>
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

      {generatedImages.length > 0 && (
        <div className="mt-8">
          <h3 className="text-lg font-medium">Generated Images</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 mt-4">
            {generatedImages.map((image, index) => (
              <Card key={index}>
                <Image
                  src={image.signed_url}
                  alt={`Generated image ${index + 1}`}
                  width={300}
                  height={300}
                  className="object-cover w-full h-full"
                />
              </Card>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
