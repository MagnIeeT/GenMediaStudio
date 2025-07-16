"use client";

import { TRPCProvider } from "@/trpc/client";
import { ProgressProvider } from "@bprogress/next/app";
import type { Session } from "next-auth";
import { SessionProvider } from "next-auth/react";

type Props = {
  children: React.ReactNode;
  session: Session | null;
};

export default function Provider({ children, session }: Props) {
  return (
    <SessionProvider session={session}>
      <ProgressProvider
        height="2px"
        color="oklch(.488 .243 264.376)"
        options={{ showSpinner: false }}
        shallowRouting
      >
        <TRPCProvider>{children}</TRPCProvider>
      </ProgressProvider>
    </SessionProvider>
  );
}
