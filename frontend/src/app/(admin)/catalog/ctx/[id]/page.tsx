import { getProductCtxAction } from "@/actions/product-contextualization";
import { TitleBar } from "@/components/title-bar";
import samples from "@/data/prebuilt_product_recontextualization_pairs.json";
import Image from "next/image";
import { notFound } from "next/navigation";

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const contextualization =
    samples.product_contextualizations.find((p) => p.id === id) ??
    (await getProductCtxAction(id));

  if (!contextualization) notFound();

  return (
    <>
      <TitleBar
        title={contextualization.name}
        description="Product Contextualization"
      />
      <div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
          <div>
            <h2 className="text-2xl font-semibold mb-4">Generated Image</h2>
            <div className="aspect-square relative">
              <Image
                src={contextualization.generated_image.signed_url}
                alt={contextualization.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
          <div>
            <h2 className="text-2xl font-semibold mb-4">Input Image</h2>
            <div className="aspect-square relative">
              <Image
                src={contextualization.input_product_images[0].signed_url}
                alt={contextualization.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
        </div>
        <div className="mt-8">
          {contextualization.prompt && (
            <>
              <h2 className="text-2xl font-semibold mb-4">Prompt</h2>
              <p className="text-muted-foreground">
                {contextualization.prompt}
              </p>
            </>
          )}
          <h2 className="text-2xl font-semibold mt-8 mb-4">Aspect Ratio</h2>
          <p className="text-muted-foreground">
            {contextualization.aspect_ratio ?? "1:1"}
          </p>
        </div>
      </div>
    </>
  );
}
