import { ProductPhotoshootForm } from "@/components/product-photoshoot/product-photoshoot-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Product Photoshoot",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="New Product Photoshoot"
        description="Generate a new photoshoot of a product."
      />
      <ProductPhotoshootForm />
    </>
  );
}
