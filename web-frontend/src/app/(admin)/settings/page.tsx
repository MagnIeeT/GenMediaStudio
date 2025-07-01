import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Settings",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Settings"
        description="Manage your application settings."
      />
    </>
  );
}
