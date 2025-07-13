import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Plus, Shirt } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Virtual Try-on",
};

export default function Page() {
  const vtons = [];

  return (
    <>
      <TitleBar
        title="Virtual Try-on"
        description="Try your clothing products on a model."
      />
      {vtons.length ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<Shirt className="w-16 h-16 text-muted-foreground" />}
            title="No Try-ons Yet"
            description="You haven't generated any virtual try-on images yet. Get started by creating a new one."
            action={{
              label: "New Virtual Try-on",
              href: "/vton/new",
            }}
          />
        </div>
      )}
      <Fab href="/vton/new" tooltip="New Virtual Try-on">
        <Plus />
      </Fab>
    </>
  );
}
