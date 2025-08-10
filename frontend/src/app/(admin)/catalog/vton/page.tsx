import { listVtonsAction } from "@/actions/vton";
import { TitleBar } from "@/components/title-bar";
import { DownloadButton } from "@/components/ui/download-button";
import { EntityImage } from "@/components/ui/entity-image";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import samples from "@/data/prebuilt_product_vton_pairs.json";
import { Images, Plus } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Virtual Try-on",
};

export default async function Page() {
  const vtons = await listVtonsAction();
  const hasImages = vtons && vtons.vtons.length > 0;

  return (
    <>
      <TitleBar
        title="Virtual Try-on"
        description="Allow customers to virtually try on your products by uploading a model image and selecting a clothing item."
      />
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Made by You</h2>
        </div>
        {hasImages ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {vtons.vtons.map((vton) => (
              <div
                key={vton.id}
                className="aspect-[3/4] relative overflow-hidden rounded-lg group"
              >
                <Link href={`/catalog/vton/${vton.id}`}>
                  <EntityImage
                    src={vton.generated_image.signed_url}
                    alt={vton.name}
                    draggable={false}
                    fill
                    className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                  />
                </Link>
                <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                  <DownloadButton
                    imageUrl={vton.generated_image.signed_url}
                    imageName={vton.name}
                  />
                </div>
              </div>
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
                href: "/catalog/vton/new",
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
          {samples.vtons.map((vton) => (
            <div
              key={vton.id}
              className="aspect-[3/4] relative overflow-hidden rounded-lg group"
            >
              <Link href={`/catalog/vton/${vton.id}`}>
                <EntityImage
                  src={vton.generated_image.signed_url}
                  alt={vton.name}
                  draggable={false}
                  fill
                  className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                />
              </Link>
              <div className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity">
                <DownloadButton
                  imageUrl={vton.generated_image.signed_url}
                  imageName={vton.name}
                />
              </div>
            </div>
          ))}
        </div>
      </div>
      <Fab href="/catalog/vton/new" tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
