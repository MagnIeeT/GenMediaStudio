"use client";

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuShortcut,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
  useSidebar,
} from "@/components/ui/sidebar";
import { trpc } from "@/trpc/client";
import { Team } from "@/types/sidebar";
import { Building2, ChevronsUpDown, Plus, Sparkles } from "lucide-react";
import { useSession } from "next-auth/react";
import Image from "next/image";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";

export function TeamSwitcher() {
  const { data: session } = useSession();
  const userEmail = session?.user?.email;

  const { data: metadata } = trpc.user.getMetadata.useQuery(
    {
      email: userEmail!,
    },
    {
      enabled: !!userEmail,
    }
  );
  const { teams, activeTeamId } = metadata ?? {};
  const { isMobile } = useSidebar();
  const router = useRouter();
  const utils = trpc.useUtils();

  const [optimisticTeam, setOptimisticTeam] = useState<Team | undefined>();

  useEffect(() => {
    setOptimisticTeam(teams?.find((team) => team.id === activeTeamId));
  }, [teams, activeTeamId]);

  const { mutate: setActiveTeam } = trpc.user.setActiveTeam.useMutation({
    onMutate: async (newTeam) => {
      await utils.user.getMetadata.cancel();
      const previousTeam = optimisticTeam;
      setOptimisticTeam(teams?.find((team) => team.id === newTeam.teamId));
      return { previousTeam };
    },
    onError: (err, newTeam, context) => {
      setOptimisticTeam(context?.previousTeam);
    },
    onSettled: () => {
      utils.user.getMetadata.invalidate();
      router.refresh();
    },
  });

  const handleTeamChange = (team: Team) => {
    setActiveTeam({ teamId: team.id });
  };

  const activeTeam = optimisticTeam;

  if (!activeTeam) {
    return (
      <SidebarMenuButton
        size="lg"
        className="data-[state=open]:bg-sidebar-accent data-[state=open]:text-sidebar-accent-foreground"
      >
        <div className="bg-sidebar-primary text-sidebar-primary-foreground flex aspect-square size-8 items-center justify-center rounded-lg">
          <Sparkles className="size-4" />
        </div>
        <div className="grid flex-1 text-left text-sm leading-tight">
          <span className="truncate font-medium">GenStudio</span>
          <span className="truncate text-xs">Google Cloud Vertex AI</span>
        </div>
      </SidebarMenuButton>
    );
  }

  return (
    <SidebarMenu>
      <SidebarMenuItem>
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <SidebarMenuButton
              size="lg"
              className="data-[state=open]:bg-sidebar-accent data-[state=open]:text-sidebar-accent-foreground"
            >
              {activeTeam?.logo ? (
                <Image
                  src={activeTeam.logo}
                  alt={activeTeam.name}
                  width={32}
                  height={32}
                  className="rounded-lg"
                />
              ) : (
                <div className="bg-sidebar-primary text-sidebar-primary-foreground flex aspect-square size-8 items-center justify-center rounded-lg">
                  <Building2 className="size-4" />
                </div>
              )}
              <div className="grid flex-1 text-left text-sm leading-tight">
                <span className="truncate font-medium">{activeTeam.name}</span>
                <span className="truncate text-xs">GenStudio</span>
              </div>
              <ChevronsUpDown className="ml-auto" />
            </SidebarMenuButton>
          </DropdownMenuTrigger>
          <DropdownMenuContent
            className="w-(--radix-dropdown-menu-trigger-width) min-w-56 rounded-lg"
            align="start"
            side={isMobile ? "bottom" : "right"}
            sideOffset={4}
          >
            <DropdownMenuLabel className="text-muted-foreground text-xs">
              Teams
            </DropdownMenuLabel>
            {teams?.map((team, index) => (
              <DropdownMenuItem
                key={team.id}
                onClick={() => handleTeamChange(team)}
                className="gap-2 p-2"
              >
                {team.logo ? (
                  <Image
                    src={team.logo}
                    alt={`${team.name} logo`}
                    width={24}
                    height={24}
                    className="rounded-md"
                  />
                ) : (
                  <div className="flex size-6 items-center justify-center rounded-md border">
                    <Building2 className="size-3.5 shrink-0" />
                  </div>
                )}
                {team.name}
                <DropdownMenuShortcut>⌘{index + 1}</DropdownMenuShortcut>
              </DropdownMenuItem>
            ))}
            <DropdownMenuSeparator />
            <DropdownMenuItem className="gap-2 p-2 cursor-pointer" asChild>
              <Link
                className="text-muted-foreground font-medium"
                href="/teams/new"
              >
                <div className="flex size-6 items-center justify-center rounded-md border bg-transparent">
                  <Plus className="size-4" />
                </div>
                Add team
              </Link>
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </SidebarMenuItem>
    </SidebarMenu>
  );
}
