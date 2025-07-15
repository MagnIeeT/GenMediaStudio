import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Virtual Try-on",
};

export default function Page() {
  const hasImages = false;

  return (
    <>
      <TitleBar
        title="Virtual Try-on"
        description="Allow customers to virtually try on your products by uploading a model image and selecting a clothing item."
      />
      {hasImages ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Images className="w-16 h-16 text-muted-foreground" />}
            title="No Images Yet"
            description="You haven't generated any images yet. Get started by creating a new one."
            action={{
              label: "Generate Image",
              href: "/catalog/vton/new",
            }}
          />
        </div>
      )}
      <Fab href="/catalog/vton/new" tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
