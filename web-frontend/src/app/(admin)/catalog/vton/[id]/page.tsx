import { TitleBar } from "@/components/title-bar";
import samples from "@/data/prebuilt_product_vton_pairs.json";
import Image from "next/image";
import { notFound } from "next/navigation";

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const vton = samples.vtons.find((p) => p.id === id);

  if (!vton) notFound();

  return (
    <>
      <TitleBar title={vton.name} description="Virtual Try-on Details" />
      <div className="p-4">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <h2 className="text-2xl font-bold mb-4">Generated Image</h2>
            <div className="aspect-[3/4] relative">
              <Image
                src={vton.generated_image.signed_uri}
                alt={vton.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
          <div>
            <h2 className="text-2xl font-bold mb-4">Person Image</h2>
            <div className="aspect-[3/4] relative">
              <Image
                src={vton.person_image.signed_uri}
                alt={vton.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
          <div>
            <h2 className="text-2xl font-bold mb-4">Product Image</h2>
            <div className="aspect-square relative">
              <Image
                src={vton.product_image.signed_uri}
                alt={vton.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
        </div>
        <div className="mt-8">
          <h2 className="text-2xl font-bold mt-8 mb-4">Aspect Ratio</h2>
          <p className="text-muted-foreground">{vton.aspect_ratio}</p>
        </div>
      </div>
    </>
  );
}
