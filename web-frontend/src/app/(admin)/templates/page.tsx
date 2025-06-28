import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { LayoutTemplate, Plus } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Templates",
};

export default function Page() {
  const hasTemplates = false;

  return (
    <div className="container flex flex-col flex-1 gap-6 px-6 py-8 sm:px-10 lg:px-12">
      <TitleBar
        title="Templates"
        description="Create templates to guide your AI generations, ensuring consistent style and content."
      />
      {hasTemplates ? null : (
        <div className="flex items-center justify-center h-full">
          <NonIdealState
            icon={
              <LayoutTemplate className="w-16 h-16 text-muted-foreground" />
            }
            title="No Templates Yet"
            description="You haven't created any templates yet. Get started by creating a new one."
            action={{
              label: "Create Template",
              href: "/templates/new",
            }}
          />
        </div>
      )}
      <Fab href="/templates/new" tooltip="Create Template">
        <Plus />
      </Fab>
    </div>
  );
}
