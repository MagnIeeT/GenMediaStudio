import * as React from "react";

import { getChatHistory } from "@/actions/chat";
import { Assistant } from "@/components/ui/assistant";
import { Sidebar, SidebarContent } from "@/components/ui/sidebar";

export async function ChatSidebar(props: React.ComponentProps<typeof Sidebar>) {
  const initialMessages = await getChatHistory();
  return (
    <Sidebar side="right" {...props}>
      <SidebarContent>
        <Assistant initialMessages={initialMessages} />
      </SidebarContent>
    </Sidebar>
  );
}
