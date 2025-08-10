"use client";

import {
  SidebarGroup,
  SidebarGroupLabel,
  SidebarMenu,
  SidebarMenuButton,
  SidebarMenuItem,
} from "@/components/ui/sidebar";
import { useRef } from "react";

export const ElementsPanel = ({
  onAddText,
  onAddImage,
  onAddShape,
}: {
  onAddText: () => void;
  onAddImage: (src: string) => void;
  onAddShape: () => void;
}) => {
  const imageInputRef = useRef<HTMLInputElement>(null);

  return (
    <SidebarGroup>
      <SidebarGroupLabel>Elements</SidebarGroupLabel>
      <SidebarMenu>
        <SidebarMenuItem>
          <SidebarMenuButton onClick={onAddText}>Add Text</SidebarMenuButton>
        </SidebarMenuItem>
        <SidebarMenuItem>
          <input
            type="file"
            accept="image/*"
            onChange={(e) => {
              const file = e.target.files?.[0];
              if (file) {
                const reader = new FileReader();
                reader.onload = () => {
                  onAddImage(reader.result as string);
                };
                reader.readAsDataURL(file);
              }
            }}
            style={{ display: "none" }}
            ref={imageInputRef}
          />
          <SidebarMenuButton
            onClick={() => imageInputRef.current?.click()}
            className="w-full"
          >
            Add Image
          </SidebarMenuButton>
        </SidebarMenuItem>
        <SidebarMenuItem>
          <SidebarMenuButton onClick={onAddShape}>
            Add Rectangle
          </SidebarMenuButton>
        </SidebarMenuItem>
      </SidebarMenu>
    </SidebarGroup>
  );
};
