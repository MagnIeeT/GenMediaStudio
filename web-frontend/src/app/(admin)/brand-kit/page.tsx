import BrandKits from "@/components/brand-kit/brand-kits";
import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { PlusIcon } from "lucide-react";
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
      <Fab href="/brand-kit/new" tooltip="Create Brand Kit">
        <PlusIcon />
      </Fab>
    </>
  );
}
