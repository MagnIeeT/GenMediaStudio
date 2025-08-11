"use server";

import { AgentService } from "@/lib/adk-agent";
import { auth } from "@/lib/auth";
import { UIMessage } from "ai";
import { v4 as uuidv4 } from "uuid";

export async function getChatHistory() {
  const session = await auth();
  if (!session?.metadata.firebaseUid) {
    return [];
  }

  const agentService = new AgentService(session?.metadata.firebaseUid);
  const history = await agentService.getSession();
  const transformedHistory = history?.events
    .filter((event) => {
      const textPart = event.content.parts.find((part) => part.text);
      return !!textPart;
    })
    .map((event) => {
      const textPart = event.content.parts.find((part) => part.text);
      return {
        id: uuidv4(),
        role: event.content.role === "model" ? "assistant" : "user",
        parts: [
          {
            type: "text",
            text: textPart?.text ?? "",
          },
        ],
      } as UIMessage;
    });

  return transformedHistory;
}
