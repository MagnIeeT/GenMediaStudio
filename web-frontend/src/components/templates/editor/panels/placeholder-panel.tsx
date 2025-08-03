"use client";

import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar";

export function PlaceholderPanel({
  onAddHeadline,
  onAddBody,
  onAddCTA,
  onAddImagePlaceholder,
  placeholderExists,
}: {
  onAddHeadline: () => void;
  onAddBody: () => void;
  onAddCTA: () => void;
  onAddImagePlaceholder: () => void;
  placeholderExists: (placeholderType: string) => boolean;
}) {
  return (
    <SidebarGroup>
      <SidebarGroupLabel>Placeholders</SidebarGroupLabel>
      <SidebarMenu>
        <SidebarMenuItem>
          <SidebarMenuButton
            onClick={onAddHeadline}
            disabled={placeholderExists("headline")}
          >
            Add Headline
          </SidebarMenuButton>
        </SidebarMenuItem>
        <SidebarMenuItem>
          <SidebarMenuButton
            onClick={onAddBody}
            disabled={placeholderExists("body")}
          >
            Add Body
          </SidebarMenuButton>
        </SidebarMenuItem>
        <SidebarMenuItem>
          <SidebarMenuButton
            onClick={onAddCTA}
            disabled={placeholderExists("cta")}
          >
            Add CTA
          </SidebarMenuButton>
        </SidebarMenuItem>
        <SidebarMenuItem>
          <SidebarMenuButton
            onClick={onAddImagePlaceholder}
            disabled={placeholderExists("image")}
          >
            Add Image
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    </SidebarGroup>
  );
}
