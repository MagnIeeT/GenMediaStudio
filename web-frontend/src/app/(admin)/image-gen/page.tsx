import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Images, LayoutTemplate, Plus, Type } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Image Generation",
};

export default function Page() {
  const hasImages = false;
  const actions = [
    {
      label: "Create with Prompt",
      icon: <Type />,
      href: "/image-gen/new",
    },
    {
      label: "Create with Template",
      icon: <LayoutTemplate />,
      href: "/image-gen/new-with-template",
    },
    {
      label: "Create with Product Image",
      icon: <Images />,
      href: "/image-gen/new-with-product",
    },
  ];

  return (
    <>
      <TitleBar
        title="Image Generation"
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
              href: "/image-gen/new",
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
