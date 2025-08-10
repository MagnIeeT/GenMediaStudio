import { listResultsAction } from "@/actions/product-contextualization";
import { TitleBar } from "@/components/title-bar";
import { EntityImage } from "@/components/ui/entity-image";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import samples from "@/data/prebuilt_product_recontextualization_pairs.json";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Product Contextualization",
};

export default async function Page() {
  const results = await listResultsAction();
  const hasImages = results && results.product_contextualizations.length > 0;

  return (
    <>
      <TitleBar
        title="Product Contextualization"
        description="Place your products in various contexts and environments to create compelling marketing images."
      />
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Made by You</h2>
        </div>
        {hasImages ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {results.product_contextualizations.map((contextualization) => (
              <Link
                key={contextualization.id}
                href={`/catalog/ctx/${contextualization.id}`}
              >
                <div className="aspect-square relative overflow-hidden rounded-lg">
                  <EntityImage
                    src={contextualization.generated_image.signed_url}
                    alt={contextualization.name}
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
                href: "/catalog/ctx/new",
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
          {samples.product_contextualizations.map((contextualization) => (
            <Link
              key={contextualization.id}
              href={`/catalog/ctx/${contextualization.id}`}
            >
              <div className="aspect-square relative overflow-hidden rounded-lg">
                <EntityImage
                  src={contextualization.generated_image.signed_url}
                  alt={contextualization.name}
                  draggable={false}
                  fill
                  className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                />
              </div>
            </Link>
          ))}
        </div>
      </div>
      <Fab href="/catalog/ctx/new" tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
