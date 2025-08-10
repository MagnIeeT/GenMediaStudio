"use client";

import { Thread } from "@/components/ui/assistant/thread";
import { useChat } from "@ai-sdk/react";
import {
  AssistantRuntimeProvider,
  CompositeAttachmentAdapter,
  SimpleImageAttachmentAdapter,
  SimpleTextAttachmentAdapter,
} from "@assistant-ui/react";
import { useAISDKRuntime } from "@assistant-ui/react-ai-sdk";
import type { UIMessage } from "ai";

export function Assistant({
  initialMessages,
}: {
  initialMessages?: UIMessage[];
}) {
  const chat = useChat({
    messages: initialMessages,
  });
  const runtime = useAISDKRuntime(chat, {
    adapters: {
      attachments: new CompositeAttachmentAdapter([
        new SimpleImageAttachmentAdapter(),
        new SimpleTextAttachmentAdapter(),
      ]),
    },
  });

  return (
    <AssistantRuntimeProvider runtime={runtime}>
      <Thread />
    </AssistantRuntimeProvider>
  );
}
