import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Logo Set",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Logo Set"
        description="The logo set includes various logos and icons that represent the brand. It contains different versions of the logo, such as full color, monochrome, and icon-only versions."
      />
    </>
  );
}
