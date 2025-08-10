"use client";

import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AdVideoStatusResponse, Scene } from "@/types/video-ads";
import { Edit } from "lucide-react";
import Image from "next/image";
import { useState } from "react";
import { SceneEditorDialog } from "./scene-editor-dialog";

interface SceneCardProps {
  scene: Scene;
  index: number;
  status?: AdVideoStatusResponse;
}

export function SceneEditCard({ scene, index }: SceneCardProps) {
  const [open, setOpen] = useState(false);

  return (
    <>
      <Card className="pb-0 overflow-hidden">
        <CardHeader className="flex flex-row items-center justify-between">
          <CardTitle>Scene {index + 1}</CardTitle>
          <Button variant="outline" size="sm" onClick={() => setOpen(true)}>
            <Edit className="mr-0.5" />
            Edit
          </Button>
        </CardHeader>
        <CardContent className="px-0">
          {scene.generated_image && (
            <Image
              src={scene.generated_image.signed_url}
              alt={`Generated image ${index + 1}`}
              draggable={false}
              width={512}
              height={512}
            />
          )}
        </CardContent>
      </Card>
      <SceneEditorDialog
        scene={scene}
        index={index}
        open={open}
        onOpenChange={setOpen}
      />
    </>
  );
}
