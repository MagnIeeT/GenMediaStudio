import {
  streamText,
  type CoreMessage,
  type LanguageModelV1StreamPart,
} from "ai"; // Import necessary types
import { GoogleAuth } from "google-auth-library";
import { NextResponse } from "next/server";

export const maxDuration = 30;

export async function POST(req: Request) {
  const { messages } = await req.json();

  // Extract the latest user message from the Vercel AI SDK messages array
  const lastUserMessage = messages[messages.length - 1];
  const userPrompt = lastUserMessage.content;

  const sessionId = "default-session-id-for-adk";

  const projectId = process.env.PROJECT_ID;
  const location = "us-central1";
  const agentId = process.env.AGENT_ID;

  if (!projectId || !location || !agentId) {
    return NextResponse.json(
      { error: "Missing required environment variables" },
      { status: 500 }
    );
  }

  try {
    const auth = new GoogleAuth({
      scopes: "https://www.googleapis.com/auth/cloud-platform",
    });
    const client = await auth.getClient();
    const accessToken = (await client.getAccessToken()).token;

    const url = `https://${location}-aiplatform.googleapis.com/v1/projects/${projectId}/locations/${location}/reasoningEngines/${agentId}:streamQuery`;

    const adkResponse = await fetch(url, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        input: {
          prompt: userPrompt,
          session: sessionId,
        },
      }),
    });

    if (!adkResponse.ok) {
      const errorText = await adkResponse.text();
      console.error(
        "Error from Reasoning Engine:",
        adkResponse.status,
        errorText
      );
      return NextResponse.json(
        { error: `Failed to communicate with agent: ${errorText}` },
        { status: adkResponse.status }
      );
    }

    const adkData = await adkResponse.json();
    console.log("ADK Raw Response Data:", adkData);

    const agentReplyContent =
      adkData.output?.text ||
      adkData.output?.message?.text ||
      JSON.stringify(adkData.output);

    const readableStream = new ReadableStream({
      async start(controller) {
        if (req.signal.aborted) {
          controller.close();
          return;
        }
        const textPart = JSON.stringify({
          type: "textDelta",
          textDelta: agentReplyContent,
        });
        controller.enqueue(new TextEncoder().encode(textPart + "\n"));
        controller.close();
      },
      cancel() {
        console.log("ReadableStream cancelled by client.");
      },
    });

    const result = streamText({
      model: {
        specificationVersion: "v1",
        provider: "google-adk-custom",
        modelId: "reasoning-engine-agent",
        defaultObjectGenerationMode: "json",

        doGenerate: async function () {
          throw new Error(
            "doGenerate not implemented for this custom model (only streaming is supported)."
          );
        },

        doStream: async function () {
          return {
            stream: readableStream as ReadableStream<LanguageModelV1StreamPart>,
            rawCall: { rawPrompt: userPrompt, rawSettings: {} },
          };
        },
      },
      messages: messages as CoreMessage[],
    });

    return result.toDataStreamResponse();
  } catch (error) {
    console.error("Error processing request:", error);
    return NextResponse.json(
      { error: "Internal Server Error" },
      { status: 500 }
    );
  }
}
