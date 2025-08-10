import * as React from "react";

import { Assistant } from "@/components/ui/assistant";
import { Sidebar, SidebarContent } from "@/components/ui/sidebar";

export async function ChatSidebar(props: React.ComponentProps<typeof Sidebar>) {
  return (
    <Sidebar side="right" {...props}>
      <SidebarContent>
        <Assistant />
      </SidebarContent>
    </Sidebar>
  );
}
