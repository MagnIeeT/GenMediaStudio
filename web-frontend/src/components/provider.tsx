"use client";

import { TeamProvider } from "@/providers/team-provider";
import { TRPCProvider } from "@/trpc/client";
import type { TeamState } from "@/types/team";
import { ProgressProvider } from "@bprogress/next/app";
import type { Session } from "next-auth";
import { SessionProvider } from "next-auth/react";

type Props = {
  initialTeam: TeamState | null;
  children: React.ReactNode;
  session: Session | null;
};

export default function Provider({ initialTeam, children, session }: Props) {
  return (
    <SessionProvider session={session}>
      <ProgressProvider
        height="2px"
        color="oklch(.488 .243 264.376)"
        options={{ showSpinner: false }}
        shallowRouting
      >
        <TRPCProvider>
          <TeamProvider initialTeam={initialTeam}>{children}</TeamProvider>
        </TRPCProvider>
      </ProgressProvider>
    </SessionProvider>
  );
}
