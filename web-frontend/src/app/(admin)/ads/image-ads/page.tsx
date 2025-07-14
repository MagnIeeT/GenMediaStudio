import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Advertising Creative - Images",
};

export default function Page() {
  const hasImages = false;

  return (
    <>
      <TitleBar
        title="Advertising Creative - Images"
        description="Generate high-quality images from text prompts, with options for style, mood, and content."
      />
      {hasImages ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Images className="w-16 h-16 text-muted-foreground" />}
            title="No Images Yet"
            description="You haven't generated any images yet. Get started by creating a new one."
            action={{
              label: "Generate Image",
              href: "/ads/image-ads/new",
            }}
          />
        </div>
      )}
      <Fab href="/ads/image-ads/new" tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
