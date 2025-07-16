"use client";

import { EditScenesTab } from "@/components/ads/tabs/edit-scenes-tab";
import { ViewGeneratedVideosTab } from "@/components/ads/tabs/view-generated-videos-tab";
import VideoAdsForm from "@/components/ads/video-ads-form";
import { TitleBar } from "@/components/title-bar";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useVideoAdsStore } from "@/store/video-ads";

export default function Page() {
  const { scenes, adId, activeTab, setActiveTab } = useVideoAdsStore();

  return (
    <>
      <TitleBar
        title="Generate Video Ad"
        description="Create a new video ad in three simple steps."
      />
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
    </>
  );
}
