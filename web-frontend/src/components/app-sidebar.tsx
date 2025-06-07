"use client";

import * as React from "react";

import { AppLogo } from "@/components/app-logo";
import { NavMain } from "@/components/nav-main";
import { NavProjects } from "@/components/nav-projects";
import { NavUser } from "@/components/nav-user";
import {
  Sidebar,
  SidebarContent,
  SidebarFooter,
  SidebarHeader,
  SidebarRail,
} from "@/components/ui/sidebar";
import { SIDEBAR_CONFIG } from "@/config/sidebar";

export function AppSidebar({ ...props }: React.ComponentProps<typeof Sidebar>) {
  return (
    <Sidebar collapsible="icon" {...props}>
      <SidebarHeader>
        <AppLogo />
      </SidebarHeader>
      <SidebarContent>
        <NavMain items={SIDEBAR_CONFIG.navMain} />
        <NavProjects projects={SIDEBAR_CONFIG.projects} />
      </SidebarContent>
      <SidebarFooter>
        <NavUser user={SIDEBAR_CONFIG.user} />
      </SidebarFooter>
      <SidebarRail />
    </Sidebar>
  );
}
