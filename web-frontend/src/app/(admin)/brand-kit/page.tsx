import BrandKits from "@/components/brand-kit/brand-kits";
import CreateBrandKitBtn from "@/components/brand-kit/create-btn";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Brand Kit",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Brand Kit"
        description="The brand kit contains all the assets you need to represent your brand, including color palette, logo set, and font styles."
      />
      <BrandKits />
      <CreateBrandKitBtn />
    </>
  );
}
