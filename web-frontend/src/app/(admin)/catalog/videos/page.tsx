import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Plus, Video } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Catalog Generation - Videos",
};

export default function Page() {
  const hasVideos = false;

  return (
    <>
      <TitleBar
        title="Catalog Generation - Videos"
        description="Generate high-quality videos from text prompts, with options for style, mood, and content."
      />
      {hasVideos ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Video className="w-16 h-16 text-muted-foreground" />}
            title="No Videos Yet"
            description="You haven't generated any videos yet. Get started by creating a new one."
            action={{
              label: "Generate Video",
              href: "/catalog/videos/new",
            }}
          />
        </div>
      )}
      <Fab href="/catalog/videos/new" tooltip="New Video">
        <Plus />
      </Fab>
    </>
  );
}
