"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useVideoAdsStore } from "@/store/video-ads";
import { EditScenesTab } from "./tabs/edit-scenes-tab";
import { ViewGeneratedVideosTab } from "./tabs/view-generated-videos-tab";
import VideoAdsForm from "./video-ads-form";

export function VideoAdWorkflow() {
  const { scenes, adId, activeTab, setActiveTab } = useVideoAdsStore();

  return (
    <Tabs value={activeTab} onValueChange={setActiveTab}>
      <TabsList className="w-full mb-6">
        <TabsTrigger value="generate">Generate Scenes</TabsTrigger>
        <TabsTrigger value="edit" disabled={scenes.length === 0}>
          Generate Videos
        </TabsTrigger>
        <TabsTrigger value="view-generated" disabled={!adId}>
          Finalize Video
        </TabsTrigger>
      </TabsList>
      <TabsContent value="generate">
        <VideoAdsForm />
      </TabsContent>
      <TabsContent value="edit">
        <EditScenesTab />
      </TabsContent>
      <TabsContent value="view-generated">
        <ViewGeneratedVideosTab />
      </TabsContent>
    </Tabs>
  );
}
