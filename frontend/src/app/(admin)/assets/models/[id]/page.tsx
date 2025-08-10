import { getModelByIdAction } from "@/actions/model";
import { TitleBar } from "@/components/title-bar";
import models from "@/data/prebuilt_input_models_vton.json";
import { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";

export const metadata: Metadata = {
  title: "Model Details",
};

export default async function Page({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const model =
    models.models.find((m) => m.id === id) ?? (await getModelByIdAction(id));

  if (!model) notFound();

  return (
    <>
      <TitleBar title={model.name} description="Model" />
      <div className="px-4 sm:px-0">
        <div className="relative aspect-square">
          <Image
            src={model.image.signed_url}
            alt={model.name}
            fill
            className="object-contain rounded-md"
          />
        </div>
      </div>
    </>
  );
}
