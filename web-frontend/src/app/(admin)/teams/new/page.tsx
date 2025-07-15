import { NewTeamForm } from "@/components/teams/new-team-form";
import { TitleBar } from "@/components/title-bar";
import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "New Team",
};

export default function Page() {
  return (
    <>
      <TitleBar title="New Team" description="Create a new team." />
      <NewTeamForm />
    </>
  );
}
