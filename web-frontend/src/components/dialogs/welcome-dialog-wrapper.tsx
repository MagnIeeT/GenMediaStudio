"use client";

import { usePathname } from "next/navigation";
import { WelcomeDialog } from "./welcome-dialog";

export function WelcomeDialogWrapper({ hasNoTeams }: { hasNoTeams: boolean }) {
  const pathname = usePathname();
  const showWelcomeDialog = hasNoTeams && pathname !== "/teams/new";

  return <>{showWelcomeDialog && <WelcomeDialog />}</>;
}
