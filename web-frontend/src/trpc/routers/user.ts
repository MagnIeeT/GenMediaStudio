import { FirestoreAdapter } from "@/lib/firebase-admin";
import { createTRPCRouter, publicProcedure } from "@/trpc/init";
import type { User } from "next-auth";
import { z } from "zod";

const adapter = FirestoreAdapter();

const userSchema = z.object({
  id: z.string(),
  name: z.string().nullish(),
  email: z.email("Invalid email address"),
  image: z.url().nullish(),
});

export const userRouter = createTRPCRouter({
  getMetadata: publicProcedure
    .input(z.object({ email: z.email() }))
    .query(async ({ input }) => {
      try {
        const metadata = await adapter.getUserByEmail(input.email);
        const teams = await adapter.getTeams(metadata?.teams);
        return {
          firebaseUid: metadata?.id ?? "",
          teams,
        };
      } catch (error) {
        console.error("tRPC getMetadata query failed:", error);
        return { firebaseUid: "" };
      }
    }),
  login: publicProcedure.input(userSchema).mutation(async ({ input: user }) => {
    try {
      const dbUser = await adapter.getUserByEmail(user.email);
      if (!dbUser) {
        await adapter.createUser(user as User);
      }
      return { isAllowed: true };
    } catch (error) {
      console.error("tRPC login mutation failed:", error);
      return { isAllowed: false };
    }
  }),
});
