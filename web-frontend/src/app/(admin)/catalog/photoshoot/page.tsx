import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Product Photoshoot",
};

export default function Page() {
  const hasImages = false;

  return (
    <>
      <TitleBar
        title="Product Photoshoot"
        description="Change the background of your product images to create professional-looking photoshoots."
      />
      {hasImages ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Images className="w-16 h-16 text-muted-foreground" />}
            title="No Images Yet"
            description="You haven't generated any images yet. Get started by creating a new one."
            action={{
              label: "Generate Image",
              href: "/catalog/photoshoot/new",
            }}
          />
        </div>
      )}
      <Fab href="/catalog/photoshoot/new" tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
