import BrandKitForm from "@/components/brand-kit/brand-kit-form";
import { TitleBar } from "@/components/title-bar";
import { Metadata } from "next";

export const metadata: Metadata = {
  title: "Create Brand Kit",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Create Brand Kit"
        description="Create a new brand kit to represent your brand, including color palette, logo set, and font styles."
      />
      <BrandKitForm />
    </>
  );
}
