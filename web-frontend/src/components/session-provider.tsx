"use client";

import { trpc } from "@/trpc/client";
import { useSession } from "next-auth/react";

export function SessionProvider({ children }: { children: React.ReactNode }) {
  const { data: session } = useSession();
  trpc.user.getMetadata.useQuery(
    {
      email: session?.user?.email!,
    },
    {
      enabled: !!session?.user?.email,
    }
  );

  return <>{children}</>;
}
