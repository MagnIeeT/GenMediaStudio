import { getSidebarState } from "@/actions/cookie";
import { AppSidebar } from "@/components/app-sidebar";
import { WelcomeDialogWrapper } from "@/components/dialogs/welcome-dialog-wrapper";
import { Header } from "@/components/header";
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";
import { auth } from "@/lib/auth";

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const session = await auth();
  const { isSidebarOpen } = await getSidebarState();
  const hasNoTeams = (session?.metadata?.teamsCount ?? 0) === 0;
  return (
    <SidebarProvider defaultOpen={isSidebarOpen}>
      <AppSidebar />
      <SidebarInset>
        <Header />
        {children}
        <WelcomeDialogWrapper hasNoTeams={hasNoTeams} />
      </SidebarInset>
    </SidebarProvider>
  );
}
