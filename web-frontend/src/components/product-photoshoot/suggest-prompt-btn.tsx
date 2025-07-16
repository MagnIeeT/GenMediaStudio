"use client";

import { suggestPromptAction } from "@/actions/product-photoshoot";
import { Button } from "@/components/ui/button";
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
  const hasImage = form.watch("input_image_gcs_uri");

  async function handleSuggestPrompt() {
    const input_image_gcs_uri = form.getValues("input_image_gcs_uri");
    if (!input_image_gcs_uri) {
      return;
    }
    setIsLoading(true);
    try {
      const result = await suggestPromptAction({
        image_gcs_uri: input_image_gcs_uri,
        mime_type: "image/png",
      });
      if (result) {
        onSuggest(result.suggested_prompt, result.input_image_gcs_uri);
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
