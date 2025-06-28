import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, PlusIcon } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Video Generation",
};

export default function Page() {
  const hasImages = false;

  return (
    <>
      <TitleBar
        title="Video Generation"
        description="Generate high-quality videos from text prompts, with options for style, mood, and content."
      />
      {hasImages ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Images className="w-16 h-16 text-muted-foreground" />}
            title="No Videos Yet"
            description="You haven't generated any videos yet. Get started by creating a new one."
            action={{
              label: "Generate Video",
              href: "/video-gen/new",
            }}
          />
        </div>
      )}
      <Fab href="/video-gen/new" tooltip="New Video">
        <PlusIcon />
      </Fab>
    </>
  );
}
