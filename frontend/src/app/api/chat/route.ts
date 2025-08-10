import { createVertex } from "@ai-sdk/google-vertex";
import { convertToModelMessages, streamText, type UIMessage } from "ai";

export const maxDuration = 30;

const vertex = createVertex({
  project: process.env.PROJECT_ID,
  location: "us-central1",
});

export async function POST(req: Request) {
  const { messages }: { messages: UIMessage[] } = await req.json();

  const result = streamText({
    model: vertex("gemini-2.5-flash-lite"),
    messages: convertToModelMessages(messages),
  });

  return result.toUIMessageStreamResponse();
}
