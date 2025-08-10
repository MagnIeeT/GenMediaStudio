import {
  createUIMessageStream,
  createUIMessageStreamResponse,
  type TextUIPart,
  type UIMessage,
} from "ai";
import { v4 as uuidv4 } from "uuid";

export const maxDuration = 30;

function transformMessageToNewFormat(messages: UIMessage[]) {
  const lastMessage = messages[messages.length - 1];

  const textPart = lastMessage.parts.find(
    (part): part is TextUIPart => part.type === "text"
  );

  return {
    appName: "genmedia-agent-app",
    userId: "user",
    sessionId: "115ee37b-7378-46a1-934e-805a10bff1f8",
    newMessage: {
      parts: [{ text: textPart?.text ?? "" }],
      role: lastMessage.role,
    },
    streaming: true,
  };
}

export async function POST(req: Request) {
  const { messages }: { messages: UIMessage[] } = await req.json();

  const newReqBody = transformMessageToNewFormat(messages);

  const response = await fetch(
    "https://genmedia-agent-service-535227831889.us-central1.run.app/run_sse",
    {
      method: "POST",
      headers: {
        Accept: "text/event-stream",
        "Content-Type": "application/json",
      },
      body: JSON.stringify(newReqBody),
    }
  );

  if (!response.body) {
    return new Response("No response body", { status: 500 });
  }

  const sseStream = response.body;

  return createUIMessageStreamResponse({
    stream: createUIMessageStream({
      async execute({ writer }) {
        const reader = sseStream.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        const messageId = uuidv4();

        writer.write({
          type: "text-start",
          id: messageId,
        });

        while (true) {
          const { done, value } = await reader.read();
          if (done) {
            break;
          }
          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() ?? "";
          for (const line of lines) {
            console.log(line);
            if (line.startsWith("data: ")) {
              try {
                const json = JSON.parse(line.substring(6));
                if (json?.partial && json?.content?.parts?.[0].text) {
                  writer.write({
                    type: "text-delta",
                    id: messageId,
                    delta: json.content.parts[0].text,
                  });
                }
              } catch (error) {
                console.error(error);
              }
            }
          }
        }

        writer.write({
          type: "text-end",
          id: messageId,
        });
      },
    }),
  });
}
