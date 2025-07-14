import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Edit, Images, Plus, Shirt } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Catalog Generation - Images",
};

export default function Page() {
  const hasImages = false;
  const actions = [
    {
      label: "Virtual Try-On",
      icon: <Shirt />,
      href: "/catalog/images/vton",
    },
    {
      label: "Contextualization",
      icon: <Edit />,
      href: "/catalog/images/ctx",
    },
    {
      label: "Background",
      icon: <Images />,
      href: "/catalog/images/bg",
    },
  ];

  return (
    <>
      <TitleBar
        title="Catalog Generation - Images"
        description="Generate high-quality images from text prompts, with options for style, mood, and content."
      />
      {hasImages ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Images className="w-16 h-16 text-muted-foreground" />}
            title="No Images Yet"
            description="You haven't generated any images yet. Get started by creating a new one."
            action={{
              label: "Generate Image",
              href: "/catalog/images/new",
            }}
          />
        </div>
      )}
      <Fab actions={actions} tooltip="New Image">
        <Plus />
      </Fab>
    </>
  );
}
