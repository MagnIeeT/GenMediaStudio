"use client";

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { useVideoAdsStore } from "@/store/video-ads";
import { Scene } from "@/types/video-ads";
import Image from "next/image";

interface SceneEditorDialogProps {
  scene: Scene;
  index: number;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function SceneEditorDialog({
  scene,
  index,
  open,
  onOpenChange,
}: SceneEditorDialogProps) {
  const scenes = useVideoAdsStore((state) => state.scenes);
  const setScenes = useVideoAdsStore((state) => state.setScenes);

  const updateScene = (field: keyof Scene, value: string) => {
    const newScenes = [...scenes];
    newScenes[index] = { ...newScenes[index], [field]: value };
    setScenes(newScenes);
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent aria-describedby={undefined}>
        <DialogHeader>
          <DialogTitle>Edit Scene {index + 1}</DialogTitle>
        </DialogHeader>
        {scene.generated_image && (
          <Image
            alt={`Generated image ${index + 1}`}
            className="rounded-md"
            draggable={false}
            src={scene.generated_image.signed_url}
            width={512}
            height={512}
          />
        )}
        <div className="flex flex-col gap-4">
          <div className="flex flex-col gap-2">
            <Label>Video Prompt</Label>
            <Textarea
              value={scene.video_prompt}
              onChange={(e) => updateScene("video_prompt", e.target.value)}
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label>Audio Narration</Label>
            <Textarea
              value={scene.audio_narration}
              onChange={(e) => updateScene("audio_narration", e.target.value)}
            />
          </div>
          <div className="flex flex-col gap-2">
            <Label>Music Description</Label>
            <Textarea
              value={scene.music_description}
              onChange={(e) => updateScene("music_description", e.target.value)}
            />
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}
