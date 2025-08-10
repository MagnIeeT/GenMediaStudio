"use client";

import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Bot } from "lucide-react";
import { Assistant } from "./ui/assistant";
import { Fab } from "./ui/fab";

export function Chatbot() {
  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Fab position="bottom-right" tooltip="AI Assistant">
          <Bot />
        </Fab>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-96">
        <Assistant />
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
