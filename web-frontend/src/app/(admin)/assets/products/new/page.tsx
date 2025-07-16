import NewProductForm from "@/components/products/new-product-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Add Product",
};

export default function Page() {
  return (
    <>
      <TitleBar title="Add Product" description="Add a new product." />
      <NewProductForm />
    </>
  );
}
