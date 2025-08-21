import { createAdkAiSdkStream } from "@kentandrian/google-adk/ai-sdk";
import type { UIMessage } from "ai";

import { AgentService } from "@/lib/adk-agent";
import { auth } from "@/lib/auth";

export const maxDuration = 30;

export async function POST(req: Request) {
  const { messages }: { messages: UIMessage[] } = await req.json();

  const session = await auth();
  if (!session?.metadata.firebaseUid) {
    return new Response("Unauthorized", { status: 401 });
  }

  const agentService = new AgentService(session.metadata.firebaseUid);
  const response = await agentService.runSse(messages);
  return createAdkAiSdkStream(response);
}
