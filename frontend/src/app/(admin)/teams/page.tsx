import { TeamSelector } from "@/components/teams/team-selector";
import { TitleBar } from "@/components/title-bar";
import { Fab } from "@/components/ui/fab";
import { PlusIcon } from "lucide-react";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Teams",
};

export default function Page() {
  return (
    <>
      <TitleBar title="Teams" description="Manage your teams here." />
      <TeamSelector />
      <Fab href="/teams/new" tooltip="Create Team">
        <PlusIcon />
      </Fab>
    </>
  );
}
