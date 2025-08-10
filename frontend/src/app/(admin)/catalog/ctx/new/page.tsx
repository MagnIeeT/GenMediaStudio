import { ProductContextualizationForm } from "@/components/product-contextualization/product-contextualization-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Product Contextualization",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Product Contextualization"
        description="Generate a new scene for a product."
      />
      <ProductContextualizationForm />
    </>
  );
}
