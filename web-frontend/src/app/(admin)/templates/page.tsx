import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { PlusIcon } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Templates",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Templates"
        description="Create templates to guide your AI generations, ensuring consistent style and content."
      />
      <Fab href="/templates/new" tooltip="Create Template">
        <PlusIcon />
      </Fab>
    </>
  );
}
