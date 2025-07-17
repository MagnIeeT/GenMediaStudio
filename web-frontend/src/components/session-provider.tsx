"use client";

import { trpc } from "@/trpc/client";
import { useSession } from "next-auth/react";

export function SessionProvider({ children }: { children: React.ReactNode }) {
  const { data: session } = useSession();
  const userEmail = session?.user?.email;

  trpc.user.getMetadata.useQuery(
    {
      email: userEmail!,
    },
    {
      enabled: !!userEmail,
    }
  );

  return <>{children}</>;
}
