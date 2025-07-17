"use client";

import { suggestPromptAction } from "@/actions/product-contextualization";
import { Button } from "@/components/ui/button";
import sampleCtxResults from "@/data/prebuilt_product_recontextualization_pairs.json";
import { processDataURL } from "@/lib/utils";
import { Sparkles } from "lucide-react";
import { useState } from "react";
import { UseFormReturn } from "react-hook-form";
import { toast } from "sonner";
import type { ProductContextualizationFormSchema } from "./product-contextualization-form";

export default function SuggestPromptBtn({
  form,
}: {
  form: UseFormReturn<ProductContextualizationFormSchema>;
}) {
  const [isLoading, setIsLoading] = useState(false);
  const hasImage =
    form.watch("product_source") === "sample"
      ? form.watch("product_image_gcs_uri")
      : form.watch("product_image");

  async function handleSuggestPrompt() {
    if (form.watch("product_source") === "sample") {
      const uri = form.getValues("product_image_gcs_uri");
      const sample = sampleCtxResults.product_contextualizations.find((p) =>
        p.input_product_images.find((x) => x.gcs_uri === uri)
      );
      if (sample?.prompt) {
        form.setValue("prompt", sample.prompt, {
          shouldValidate: true,
        });
      }
      return;
    }
    const product_image = form.getValues("product_image");
    if (!product_image) {
      return;
    }
    setIsLoading(true);
    try {
      const { mimeType, base64 } = processDataURL(product_image);
      const result = await suggestPromptAction({
        image_base64: base64,
        mime_type: mimeType,
      });
      if (result) {
        form.setValue("prompt", result.suggested_prompt, {
          shouldValidate: true,
        });
      }
    } catch (error) {
      console.error(error);
      toast.error("Oops! Something went wrong.");
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <Button
      onClick={handleSuggestPrompt}
      disabled={!hasImage || isLoading}
      size="sm"
      type="button"
      variant="ghost"
    >
      <Sparkles className="mr-1 size-4 text-blue-500" />
      <span>{isLoading ? "Suggesting prompt..." : "Suggest prompt"}</span>
    </Button>
  );
}
