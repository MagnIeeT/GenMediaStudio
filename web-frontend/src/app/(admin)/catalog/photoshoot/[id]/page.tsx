import { getPhotoshootAction } from "@/actions/product-photoshoot";
import { TitleBar } from "@/components/title-bar";
import samples from "@/data/prebuilt_product_photoshoot_pairs.json";
import { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";

export const metadata: Metadata = {
  title: "Photoshoot",
};

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const photoshoot =
    samples.product_photoshoots.find((p) => p.id === id) ??
    (await getPhotoshootAction(id));

  if (!photoshoot) {
    notFound();
  }

  return (
    <>
      <TitleBar title={photoshoot.name} description="Photoshoot" />
      <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
        <div>
          <h2 className="text-2xl font-semibold mb-4">Generated Image</h2>
          <div className="aspect-square relative">
            <Image
              src={photoshoot.generated_image.signed_url}
              alt={photoshoot.name}
              fill
              className="object-cover rounded-lg"
            />
          </div>
        </div>
        <div>
          <h2 className="text-2xl font-semibold mb-4">Input Image</h2>
          <div className="aspect-square relative">
            <Image
              src={photoshoot.input_product_image.signed_url}
              alt={photoshoot.name}
              fill
              className="object-cover rounded-lg"
            />
          </div>
        </div>
      </div>
      <div className="mt-8">
        <h2 className="text-2xl font-semibold mb-4">Prompt</h2>
        <p className="text-muted-foreground">{photoshoot.prompt_used}</p>
        <h2 className="text-2xl font-semibold mt-8 mb-4">Aspect Ratio</h2>
        <p className="text-muted-foreground">{photoshoot.aspect_ratio}</p>
      </div>
    </>
  );
}
