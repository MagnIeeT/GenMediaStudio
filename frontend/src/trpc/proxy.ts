import { AppRouter } from "@/trpc/router";
import { createTRPCProxyClient, httpBatchLink } from "@trpc/client";
import SuperJSON from "superjson";

function getBaseUrl() {
  if (typeof window !== "undefined") return "";
  if (process.env.CLOUD_RUN_URL) return process.env.CLOUD_RUN_URL;
  return `http://localhost:3000`;
}

export const trpc = createTRPCProxyClient<AppRouter>({
  links: [
    httpBatchLink({
      url: `${getBaseUrl()}/api/trpc`,
      transformer: SuperJSON,
    }),
  ],
});
