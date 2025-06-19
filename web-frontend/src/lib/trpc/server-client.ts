import { createTRPCProxyClient, httpBatchLink } from "@trpc/client";
import { AppRouter } from "./root";

function getBaseUrl() {
  if (typeof window !== "undefined") return "";
  if (process.env.AUTH_URL) return process.env.AUTH_URL;
  return `http://localhost:3000`;
}

export const serverTrpc = createTRPCProxyClient<AppRouter>({
  links: [
    httpBatchLink({
      url: `${getBaseUrl()}/api/trpc`,
    }),
  ],
});
