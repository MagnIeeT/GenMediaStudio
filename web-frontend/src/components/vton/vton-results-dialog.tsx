"use client";

import { saveVtonAction } from "@/actions/vton";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { GenerateVtonResponse } from "@/types/vton";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState } from "react";

interface VtonResultsDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  results: GenerateVtonResponse;
  name: string;
}

export function VtonResultsDialog({
  open,
  onOpenChange,
  results,
  name,
}: VtonResultsDialogProps) {
  const router = useRouter();
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);

  async function handleSave() {
    if (selectedImage) {
      setIsSaving(true);
      try {
        await saveVtonAction({
          name,
          generated_image_uri: selectedImage,
          person_image_uri: results.original_person_image?.gcs_uri,
          product_image_uri: results.original_product_image?.gcs_uri,
        });
        onOpenChange(false);
        router.push("/catalog/vton");
      } catch (error) {
        console.error(error);
      } finally {
        setIsSaving(false);
      }
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl">
        <DialogHeader>
          <DialogTitle>Generated Images</DialogTitle>
        </DialogHeader>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mt-4">
          {results.generated_images.map((image, index) => (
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
          <Button onClick={() => onOpenChange(false)} variant="destructive">
            Close
          </Button>
          <Button onClick={handleSave} disabled={!selectedImage || isSaving}>
            {isSaving ? "Saving..." : "Save Selected Image"}
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
}
