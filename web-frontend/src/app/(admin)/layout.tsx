import { AppSidebar } from "@/components/app-sidebar";
import { Header } from "@/components/header";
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
  return (
    <SidebarProvider defaultOpen={isSidebarOpen}>
      <AppSidebar session={session} />
      <SidebarInset>
        <Header />
        <div className="container flex flex-col flex-1 gap-6 px-6 py-8 sm:px-10 lg:px-12">
          {children}
        </div>
      </SidebarInset>
    </SidebarProvider>
  );
}
