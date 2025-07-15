import { TeamsTable } from "@/components/teams/teams-table";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Teams",
};

export default function Page() {
  return (
    <>
      <TitleBar title="Teams" description="Manage your teams here." />
      <TeamsTable />
    </>
  );
}
