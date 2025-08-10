"use client";

import { usePathname } from "next/navigation";

import ThemeSwitcher from "@/components/layout/theme-switcher";
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from "@/components/ui/breadcrumb";
import { Separator } from "@/components/ui/separator";
import { SidebarTrigger } from "@/components/ui/sidebar";
import { SIDEBAR_CONFIG } from "@/config/sidebar";
import { NavItem } from "@/types/sidebar";
import { BotIcon } from "lucide-react";
import React from "react";

// Helper to find a title from sidebar config by url segment
function findTitleByUrl(segment: string, items: NavItem[]): string | null {
  for (const item of items) {
    if (item.url && item.url.replace(/^\/|\/$/g, "") === segment) {
      return item.title;
    }
    if (item.items) {
      const found = findTitleByUrl(segment, item.items);
      if (found) return found;
    }
  }
  return null;
}

// Compose breadcrumb labels from sidebar config
function getBreadcrumbs(segments: string[]) {
  const breadcrumbs: { href: string; label: string }[] = [];
  let items = SIDEBAR_CONFIG.navMain;
  let path = "";

  for (const segment of segments) {
    path += (path ? "/" : "") + segment;
    const label =
      findTitleByUrl(segment, items) ||
      segment.charAt(0).toUpperCase() + segment.slice(1);
    breadcrumbs.push({ href: "/" + path, label });
    // Dive into subitems if possible
    const found = items.find(
      (i) => i.url && i.url.replace(/^\/|\/$/g, "") === segment
    );
    if (found && found.items) items = found.items;
    else items = [];
  }
  return breadcrumbs;
}

export function Header() {
  const pathname = usePathname();
  const segments = pathname
    .replace(/^\/|\/$/g, "")
    .split("/")
    .filter(Boolean);

  const breadcrumbs = getBreadcrumbs(segments);

  return (
    <header className="flex h-16 shrink-0 justify-between items-center gap-2 transition-[width,height] ease-linear group-has-data-[collapsible=icon]/sidebar-wrapper:h-12 border-b">
      <div className="flex items-center gap-2 px-4">
        <SidebarTrigger id="app-sidebar" className="-ml-1" />
        <Separator
          orientation="vertical"
          className="mr-2 data-[orientation=vertical]:h-4"
        />
        <Breadcrumb>
          <BreadcrumbList>
            {breadcrumbs.length === 0 ? (
              <BreadcrumbItem>
                <BreadcrumbPage>Home</BreadcrumbPage>
              </BreadcrumbItem>
            ) : (
              breadcrumbs.map((crumb, idx) => (
                <React.Fragment key={crumb.href}>
                  {idx > 0 && (
                    <BreadcrumbSeparator className="hidden md:block" />
                  )}
                  {idx === breadcrumbs.length - 1 ? (
                    <BreadcrumbItem>
                      <BreadcrumbPage>{crumb.label}</BreadcrumbPage>
                    </BreadcrumbItem>
                  ) : (
                    <BreadcrumbItem className="hidden md:block">
                      <BreadcrumbLink href={crumb.href}>
                        {crumb.label}
                      </BreadcrumbLink>
                    </BreadcrumbItem>
                  )}
                </React.Fragment>
              ))
            )}
          </BreadcrumbList>
        </Breadcrumb>
      </div>
      <div className="pr-4 flex items-center gap-2">
        <ThemeSwitcher />
        <SidebarTrigger className="bg-primary" id="chat-sidebar">
          <BotIcon />
        </SidebarTrigger>
      </div>
    </header>
  );
}
