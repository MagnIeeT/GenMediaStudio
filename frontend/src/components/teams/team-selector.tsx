"use client";

import { setTeamState } from "@/actions/cookie";
import { AddUserDialog } from "@/components/teams/add-user-dialog";
import { Button } from "@/components/ui/button";
import {
  Card,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import { useTeam } from "@/providers/team-provider";
import { trpc } from "@/trpc/client";
import { Team } from "@/types/sidebar";
import { Building2 } from "lucide-react";
import Image from "next/image";
import { useRouter } from "next/navigation";

export function TeamSelector() {
  const router = useRouter();
  const { activeTeam } = useTeam();
  const { data: teams, isLoading } = trpc.team.list.useQuery();

  const handleTeamSelect = async (team: Team) => {
    await setTeamState(team.id, team.name);
    router.push("/home");
  };

  if (isLoading) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {Array.from({ length: 4 }).map((_, i) => (
          <Skeleton className="w-full h-40" key={i} />
        ))}
      </div>
    );
  }

  if (teams?.length === 0) {
    return (
      <NonIdealState
        icon={<Building2 className="w-16 h-16 text-muted-foreground" />}
        title="No teams found"
        description="Looks like you are new here?"
        action={{
          label: "Create Team",
          href: "/teams/new",
        }}
      />
    );
  }

  return (
    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
      {teams?.map((team) => (
        <Card
          key={team.id}
          className={cn({ "border-selected": activeTeam?.id === team.id })}
        >
          <CardHeader>
            <div className="flex items-center gap-3">
              {team.logo ? (
                <Image
                  src={team.logo}
                  alt={team.name}
                  width={48}
                  height={48}
                  className="rounded-md"
                />
              ) : (
                <div className="flex size-12 items-center justify-center rounded-md border bg-blue-700">
                  <Building2 className="size-6 shrink-0" />
                </div>
              )}
              <div className="flex flex-col gap-1">
                <CardTitle>{team.name}</CardTitle>
                <CardDescription>
                  {team.members_count} members &middot; Created{" "}
                  {team.created_at.toLocaleDateString()}
                </CardDescription>
              </div>
            </div>
          </CardHeader>
          <CardFooter className="flex justify-end gap-2">
            <AddUserDialog teamId={team.id} />
            <Button
              onClick={() => handleTeamSelect(team)}
              disabled={activeTeam?.id === team.id}
            >
              Select
            </Button>
          </CardFooter>
        </Card>
      ))}
    </div>
  );
}
