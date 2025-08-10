"use client";

import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useImageAdsStore } from "@/store/image-ads";
import { AddContentTab } from "./image-ad-tabs/add-content-tab";
import { SelectTemplateTab } from "./image-ad-tabs/select-template-tab";

export function ImageAdWorkflow() {
  const { activeTab, setActiveTab, template } = useImageAdsStore();

  return (
    <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-8">
      <TabsList className="w-full">
        <TabsTrigger value="select-template">Select a Template</TabsTrigger>
        <TabsTrigger value="add-content" disabled={!template}>
          Add Your Content
        </TabsTrigger>
      </TabsList>
      <TabsContent value="select-template">
        <SelectTemplateTab />
      </TabsContent>
      <TabsContent value="add-content">
        <AddContentTab />
      </TabsContent>
    </Tabs>
  );
}
