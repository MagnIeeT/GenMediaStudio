"use client";

import { generateAdVideoAction } from "@/actions/video-ads";
import { SceneEditCard } from "@/components/ads/scene-edit-card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useVideoAdsStore } from "@/store/video-ads";
import { useState } from "react";

export function EditScenesTab() {
  const { scenes, setScenes, model, setModel, setAdId, setActiveTab } =
    useVideoAdsStore();
  const [loading, setLoading] = useState(false);

  async function handleGenerateVideo() {
    setLoading(true);
    try {
      const res = await generateAdVideoAction({ scenes, model });
      if (res) {
        setAdId(res.ad_id);
        const newScenes = scenes.map((scene, index) => ({
          ...scene,
          scene_id: res.scene_responses[index].scene_id,
        }));
        console.log({ newScenes });
        setScenes(newScenes);
        setActiveTab("view-generated");
      }
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="flex flex-col gap-8">
      <div className="flex justify-between items-center">
        <div className="flex items-center gap-4">
          <Label>Model</Label>
          <Select value={model} onValueChange={setModel}>
            <SelectTrigger>
              <SelectValue placeholder="Select a model" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="veo-2.0-generate-001">Veo 2</SelectItem>
              <SelectItem value="veo-3.0-generate-preview">Veo 3</SelectItem>
            </SelectContent>
          </Select>
        </div>
        <Button onClick={handleGenerateVideo} disabled={loading}>
          {loading ? "Generating..." : "Generate Video"}
        </Button>
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {scenes.map((scene, idx) => (
          <SceneEditCard key={idx} scene={scene} index={idx} />
        ))}
      </div>
    </div>
  );
}
