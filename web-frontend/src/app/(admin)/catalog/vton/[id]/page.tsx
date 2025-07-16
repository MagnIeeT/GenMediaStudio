import { getVtonByIdAction } from "@/actions/vton";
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
  const vtonSample = samples.vtons.find((p) => p.id === id);
  const vton = vtonSample ?? (await getVtonByIdAction(id));

  if (!vton) notFound();

  return (
    <>
      <TitleBar title={vton.name} description="Virtual Try-on Details" />
      <div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          <div>
            <h2 className="text-2xl font-semibold mb-4">Generated Image</h2>
            <div className="aspect-[3/4] relative">
              <Image
                src={vton.generated_image.signed_url}
                alt={vton.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
          <div>
            <h2 className="text-2xl font-semibold mb-4">Person Image</h2>
            <div className="aspect-[3/4] relative">
              <Image
                src={vton.person_image.signed_url}
                alt={vton.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
          <div>
            <h2 className="text-2xl font-semibold mb-4">Product Image</h2>
            <div className="aspect-square relative">
              <Image
                src={vton.product_image.signed_url}
                alt={vton.name}
                fill
                className="object-cover rounded-lg"
              />
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
