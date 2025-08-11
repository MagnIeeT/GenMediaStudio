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

  const agentService = new AgentService(session.metadata.firebaseUid);
  const history = await agentService.getSession();
  const transformedHistory = history?.events
    .filter((event) => {
      const showable = event.content.parts.find(
        (part) => part.text || part.inlineData
      );
      return !!showable;
    })
    .map((event) => {
      const parts = event.content.parts
        .filter((part) => part.text || part.inlineData)
        .map((part) => {
          if (part.text) {
            return {
              type: "text",
              text: part?.text ?? "",
            };
          } else if (part.inlineData) {
            return {
              type: "file",
              mediaType: part.inlineData.mimeType,
              filename: part.inlineData.displayName,
              url: `data:${
                part.inlineData.mimeType
              };base64,${part.inlineData.data.replaceAll("_", "/")}`,
            };
          }
        });
      return {
        parts,
        id: uuidv4(),
        role: event.content.role === "model" ? "assistant" : "user",
      } as UIMessage;
    });

  return transformedHistory;
}
