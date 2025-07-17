import { TitleBar } from "@/components/title-bar";
import ctx_products from "@/data/prebuilt_input_products_recontextualization.json";
import clothing from "@/data/prebuilt_input_products_vton.json";
import { trpc } from "@/trpc/server";
import { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";

export const metadata: Metadata = {
  title: "Product Details",
};

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const product =
    [...ctx_products.products, ...clothing.products].find((p) => p.id === id) ??
    (await trpc.products.get({ id }));

  if (!product) notFound();

  return (
    <>
      <TitleBar title={product.name} description="Product" />
      <div className="px-4 sm:px-0">
        <div className="relative aspect-square">
          <Image
            src={product.image.signed_url}
            alt={product.name}
            fill
            className="object-contain rounded-md"
          />
        </div>
      </div>
    </>
  );
}
