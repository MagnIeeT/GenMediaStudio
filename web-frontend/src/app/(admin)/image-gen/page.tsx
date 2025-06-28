import { Fab } from "@/components/ui/fab";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";
import { PlusIcon } from "lucide-react";

export const metadata: Metadata = {
  title: "Image Generation",
};

export default function Page() {
  return (
    <>
      <TitleBar
        title="Image Generation"
        description="Create templates to guide your AI generations, ensuring consistent style and content."
      />
      <Fab tooltip="New Image">
        <PlusIcon />
      </Fab>
    </>
  );
}
