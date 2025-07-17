import { listPhotoshootsAction } from "@/actions/product-photoshoot";
import { TitleBar } from "@/components/title-bar";
import { EntityImage } from "@/components/ui/entity-image";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import samples from "@/data/prebuilt_product_photoshoot_pairs.json";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Product Photoshoot",
};

export default async function Page() {
  const photoshoots = await listPhotoshootsAction();
  const hasImages = photoshoots && photoshoots.product_photoshoots.length > 0;

  return (
    <>
      <TitleBar
        title="Product Photoshoot"
        description="Change the background of your product images to create professional-looking photoshoots."
      />
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Made by You</h2>
        </div>
        {hasImages ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {photoshoots.product_photoshoots.map((photoshoot) => (
              <Link
                key={photoshoot.id}
                href={`/catalog/photoshoot/${photoshoot.id}`}
              >
                <div className="aspect-square relative overflow-hidden rounded-lg">
                  <EntityImage
                    src={photoshoot.generated_image.signed_url}
                    alt={photoshoot.name}
                    draggable={false}
                    fill
                    className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                  />
                </div>
              </Link>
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
                href: "/catalog/photoshoot/new",
              }}
            />
          </div>
        )}
      </div>
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Samples</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {samples.product_photoshoots.map((photoshoot) => (
            <Link
              key={photoshoot.id}
              href={`/catalog/photoshoot/${photoshoot.id}`}
            >
              <div className="aspect-square relative overflow-hidden rounded-lg">
                <EntityImage
                  src={photoshoot.generated_image.signed_url}
                  alt={photoshoot.name}
                  draggable={false}
                  fill
                  className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                />
              </div>
            </Link>
          ))}
        </div>
      </div>
      <Fab href="/catalog/photoshoot/new" tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
