import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Plus, VenetianMask } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Models",
};

export default function Page() {
  const hasModels = false;

  return (
    <>
      <TitleBar
        title="Virtual Try-on Models"
        description="The models for your virtual try-on images."
      />
      {hasModels ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={<VenetianMask className="w-16 h-16 text-muted-foreground" />}
            title="No Models Yet"
            description="You don't have any models yet. Get started by adding one."
            action={{
              label: "Add Model",
              href: "/models/new",
            }}
          />
        </div>
      )}
      <Fab href="/models/new" tooltip="New Model">
        <Plus />
      </Fab>
    </>
  );
}
