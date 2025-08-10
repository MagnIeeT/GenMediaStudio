import { getImageAds } from "@/actions/image-ad";
import { ImageAdCard } from "@/components/ads/image-ad-card";
import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Advertising Creative - Images",
};

export default async function Page() {
  const imageAds = await getImageAds();
  const hasImages = imageAds.length > 0;

  return (
    <>
      <TitleBar
        title="Advertising Creative - Images"
        description="Create compelling image ads for your campaigns by providing a product and a brief."
      />
      {hasImages ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {imageAds.map(({ ad, template }) => (
            <ImageAdCard key={ad.id} ad={ad} template={template} />
          ))}
        </div>
      ) : (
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
