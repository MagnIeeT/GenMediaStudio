"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

import { generateImageAction } from "@/actions/product-photoshoot";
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
import prebuiltProducts from "@/data/prebuilt_input_products_photoshoot.json";
import { GeneratedImage } from "@/types/product-photoshoot";
import Image from "next/image";
import { useState } from "react";
import SuggestPromptBtn from "./feeling-lucky-btn";

export const productPhotoshootFormSchema = z.object({
  input_image_gcs_uri: z.string().min(1, {
    message: "Please select a product.",
  }),
  prompt: z.string().min(1, {
    message: "Please enter a prompt for the background.",
  }),
});
export type ProductPhotoshootFormSchema = z.infer<
  typeof productPhotoshootFormSchema
>;

export function ProductPhotoshootForm() {
  const [generatedImages, setGeneratedImages] = useState<GeneratedImage[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);

  const form = useForm<z.infer<typeof productPhotoshootFormSchema>>({
    resolver: zodResolver(productPhotoshootFormSchema),
    defaultValues: {
      input_image_gcs_uri: "",
      prompt: "",
    },
  });

  async function onSubmit(values: z.infer<typeof productPhotoshootFormSchema>) {
    setIsGenerating(true);
    setGeneratedImages([]);
    const product = prebuiltProducts.products.find(
      (p) => p.image.gcs_uri === values.input_image_gcs_uri
    );

    if (!product) {
      console.error("Selected product not found");
      setIsGenerating(false);
      return;
    }

    try {
      const result = await generateImageAction({
        ...values,
        number_of_images: 1,
        aspect_ratio: product.aspect_ratio,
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
            name="input_image_gcs_uri"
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
                <div className="flex items-center justify-between">
                  <FormLabel>Background Prompt</FormLabel>
                  <SuggestPromptBtn form={form} />
                </div>
                <FormControl>
                  <Textarea
                    placeholder="A minimalist white studio background..."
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
            {isGenerating ? "Generating..." : "Generate Photoshoot"}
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
