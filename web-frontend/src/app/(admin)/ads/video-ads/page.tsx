import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Advertising Creative - Videos",
};

export default function Page() {
  const hasImages = false;

  return (
    <>
      <TitleBar
        title="Advertising Creative - Videos"
        description="Produce engaging video ads by combining scenes, voiceovers, and text overlays."
      />
      {hasImages ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Images className="w-16 h-16 text-muted-foreground" />}
            title="No Videos Yet"
            description="You haven't generated any videos yet. Get started by creating a new one."
            action={{
              label: "Generate Video Ad",
              href: "/ads/video-ads/new",
            }}
          />
        </div>
      )}
      <Fab href="/ads/video-ads/new" tooltip="New Video Ad">
        <Plus />
      </Fab>
    </>
  );
}
