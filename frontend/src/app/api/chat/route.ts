import { ListReasoningEnginesResponse } from "@/types/reasoning-engine";
import {
  streamText,
  type CoreMessage,
  type LanguageModelV1StreamPart,
} from "ai";
import { GoogleAuth } from "google-auth-library";
import { NextResponse } from "next/server";

export const maxDuration = 30;

export async function POST(req: Request) {
  const { messages } = await req.json();

  // Extract the latest user message from the Vercel AI SDK messages array
  const lastUserMessage = messages[messages.length - 1];
  const userPrompt = lastUserMessage.content;

  // const sessionId = "default-session-id-for-adk";
  const userId = "default-user-id";

  const projectId = process.env.PROJECT_ID;
  const location = "us-central1";
  const agentName = process.env.AGENT_NAME;

  if (!projectId || !location || !agentName) {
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

    // Find agent engine instance
    const filter = `displayName="${agentName}"`;
    const listResp = await fetch(
      `https://aiplatform.googleapis.com/v1/projects/${projectId}/locations/${location}/reasoningEngines?filter=${encodeURIComponent(
        filter
      )}`,
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );

    if (!listResp.ok) {
      const errorText = await listResp.text();
      console.error("Error from Reasoning Engine:", listResp.status, errorText);
      return NextResponse.json(
        { error: `Failed to communicate with agent: ${errorText}` },
        { status: listResp.status }
      );
    }

    const listData: ListReasoningEnginesResponse = await listResp.json();

    const agent = listData.reasoningEngines?.[0];

    if (!agent) {
      return NextResponse.json(
        { error: `Reasoning engine "${agentName}" not found.` },
        { status: 404 }
      );
    }

    const agentId = agent.name.split("/").pop();

    const adkResponse = await fetch(
      `https://${location}-aiplatform.googleapis.com/v1/projects/${projectId}/locations/${location}/reasoningEngines/${agentId}:streamQuery?alt=sse`,
      {
        method: "POST",
        headers: {
          Accept: "text/event-stream",
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          classMethod: "stream_query",
          input: {
            message: userPrompt[0].text,
            user_id: userId,
          },
        }),
      }
    );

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
