"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";

import { generateProductVideoAction } from "@/actions/product-video";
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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import prebuiltProducts from "@/data/prebuilt_input_products_photoshoot.json";
import { cn } from "@/lib/utils";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState } from "react";

const predefinedPrompts = [
  {
    name: "360 Spin",
    prompt:
      "A smooth, 360-degree rotational view of the product, showcasing all angles on a clean, neutral background.",
  },
  {
    name: "Zoom In/Out",
    prompt:
      "A video that starts with a full shot of the product, then slowly zooms in to highlight key details and textures, and then zooms back out.",
  },
  {
    name: "Walking Past",
    prompt:
      "A dynamic shot where the camera appears to walk past the product, revealing it from different perspectives as if a person is passing by.",
  },
];

export const productVideoFormSchema = z.object({
  input_image_gcs_uri: z.string().min(1, {
    message: "Please select a product.",
  }),
  prompt: z.string().min(1, {
    message: "Please enter a prompt.",
  }),
});
export type ProductVideoFormSchema = z.infer<typeof productVideoFormSchema>;

export function ProductVideoForm() {
  const [isGenerating, setIsGenerating] = useState(false);
  const router = useRouter();

  const form = useForm<z.infer<typeof productVideoFormSchema>>({
    resolver: zodResolver(productVideoFormSchema),
    defaultValues: {
      input_image_gcs_uri: "",
      prompt: "",
    },
  });

  async function onSubmit(values: z.infer<typeof productVideoFormSchema>) {
    setIsGenerating(true);

    try {
      await generateProductVideoAction({
        ...values,
        input_image_mime_type: "image/png",
      });
      router.push("/catalog/videos");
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
                        className={cn(
                          "cursor-pointer py-0 overflow-hidden",
                          field.value === product.image.gcs_uri
                            ? "border-selected opacity-100"
                            : "opacity-50"
                        )}
                        onClick={() => {
                          field.onChange(product.image.gcs_uri);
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
          <FormField
            control={form.control}
            name="prompt"
            render={({ field }) => (
              <FormItem>
                <FormLabel>Prompt</FormLabel>
                <FormControl>
                  <Textarea
                    placeholder="A dynamic, exciting video..."
                    {...field}
                  />
                </FormControl>
                <Select
                  onValueChange={(value) => {
                    field.onChange(value);
                  }}
                >
                  <FormControl>
                    <SelectTrigger>
                      <SelectValue placeholder="Select a tool" />
                    </SelectTrigger>
                  </FormControl>
                  <SelectContent>
                    {predefinedPrompts.map((item, index) => (
                      <SelectItem key={index} value={item.prompt}>
                        {item.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <FormMessage />
              </FormItem>
            )}
          />
          <Button
            type="submit"
            disabled={isGenerating || !form.formState.isValid}
          >
            {isGenerating ? "Generating..." : "Generate Video"}
          </Button>
        </form>
      </Form>
    </div>
  );
}
