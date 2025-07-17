import { AppSidebar } from "@/components/app-sidebar";
import { WelcomeDialogWrapper } from "@/components/dialogs/welcome-dialog-wrapper";
import { Header } from "@/components/header";
import { SessionProvider } from "@/components/session-provider";
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";
import { auth } from "@/lib/auth";
import { cookies } from "next/headers";

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const session = await auth();
  const sidebarState = (await cookies()).get("sidebar_state");
  const isSidebarOpen = sidebarState?.value !== "false";
  const hasNoTeams = (session?.metadata.teams.length ?? 0) === 0;
  return (
    <SessionProvider>
      <SidebarProvider defaultOpen={isSidebarOpen}>
        <AppSidebar />
        <SidebarInset>
          <Header />
          {children}
          <WelcomeDialogWrapper hasNoTeams={hasNoTeams} />
        </SidebarInset>
      </SidebarProvider>
    </SessionProvider>
  );
}
