import { getSidebarState } from "@/actions/cookie";
import { AppSidebar } from "@/components/layout/app-sidebar";
import { ChatSidebar } from "@/components/layout/chat-sidebar";
import { Header } from "@/components/layout/header";
import { SidebarInset, SidebarProvider } from "@/components/ui/sidebar";
import type { CSSProperties } from "react";

export default async function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  const { isSidebarOpen: isAppSidebarOpen } = await getSidebarState(
    "app-sidebar"
  );
  const { isSidebarOpen: isChatSidebarOpen } = await getSidebarState(
    "chat-sidebar"
  );
  return (
    <SidebarProvider id="app-sidebar" defaultOpen={isAppSidebarOpen}>
      <AppSidebar />
      <SidebarProvider
        id="chat-sidebar"
        defaultOpen={isChatSidebarOpen}
        style={{ "--sidebar-width": "28rem" } as CSSProperties}
      >
        <SidebarInset>
          <Header />
          {children}
        </SidebarInset>
        <ChatSidebar />
      </SidebarProvider>
    </SidebarProvider>
  );
}
