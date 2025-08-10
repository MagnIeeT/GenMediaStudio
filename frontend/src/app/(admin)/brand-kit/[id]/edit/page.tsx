import BrandKitForm from "@/components/brand-kit/brand-kit-form";
import { TitleBar } from "@/components/title-bar";
import { trpc } from "@/trpc/server";
import { Metadata } from "next";
import { notFound } from "next/navigation";

export const metadata: Metadata = {
  title: "Edit Brand Kit",
};

type PageProps = {
  params: Promise<{ id: string }>;
};

export default async function Page({ params }: PageProps) {
  const { id } = await params;
  const brandKit = await trpc.brandKit.getBrandKit({ id });

  if (!brandKit) return notFound();

  return (
    <>
      <TitleBar
        title="Edit Brand Kit"
        description="Update your brand kit to keep your brand assets up to date."
      />
      <BrandKitForm initialData={brandKit} />
    </>
  );
}
