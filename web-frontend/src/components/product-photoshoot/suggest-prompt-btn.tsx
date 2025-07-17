"use client";

import { suggestPromptAction } from "@/actions/product-photoshoot";
import { Button } from "@/components/ui/button";
import { processDataURL } from "@/lib/utils";
import { Sparkles } from "lucide-react";
import { useState } from "react";
import { UseFormReturn } from "react-hook-form";
import { toast } from "sonner";
import type { ProductPhotoshootFormSchema } from "./product-photoshoot-form";

export default function SuggestPromptBtn({
  form,
  onSuggest,
}: {
  form: UseFormReturn<ProductPhotoshootFormSchema>;
  onSuggest: (prompt: string, gcsUri: string) => void;
}) {
  const [isLoading, setIsLoading] = useState(false);
  const hasGcsUri = form.watch("input_image_gcs_uri");
  const hasImage = form.watch("product_image");

  async function handleSuggestPrompt() {
    const values = form.getValues();
    let result;

    if (values.product_source === "sample" && values.input_image_gcs_uri) {
      setIsLoading(true);
      try {
        result = await suggestPromptAction({
          image_gcs_uri: values.input_image_gcs_uri,
          mime_type: "image/png",
        });
      } catch (error) {
        console.error(error);
        toast.error("Oops! Something went wrong.");
      } finally {
        setIsLoading(false);
      }
    } else if (values.product_source === "upload" && values.product_image) {
      setIsLoading(true);
      try {
        const { mimeType, base64 } = processDataURL(values.product_image);
        result = await suggestPromptAction({
          image_base64: base64,
          mime_type: mimeType,
        });
      } catch (error) {
        console.error(error);
        toast.error("Oops! Something went wrong.");
      } finally {
        setIsLoading(false);
      }
    }

    if (result) {
      onSuggest(result.suggested_prompt, result.input_image_gcs_uri);
    }
  }

  return (
    <Button
      onClick={handleSuggestPrompt}
      disabled={(!hasGcsUri && !hasImage) || isLoading}
      size="sm"
      type="button"
      variant="ghost"
    >
      <Sparkles className="mr-1 size-4 text-blue-500" />
      <span>{isLoading ? "Suggesting prompt..." : "Suggest prompt"}</span>
    </Button>
  );
}
