import { FirestoreAdapter } from "@/lib/firebase-admin";
import { publicProcedure, router } from "@/lib/trpc/server";
import type { User } from "next-auth";
import { z } from "zod/v4";

const adapter = FirestoreAdapter();

const userSchema = z.object({
  id: z.string(),
  name: z.string().nullish(),
  email: z.email("Invalid email address"),
  image: z.url().nullish(),
});

export const userRouter = router({
  getMetadata: publicProcedure
    .input(z.object({ email: z.email() }))
    .query(async ({ input }) => {
      try {
        const id = await adapter.getUserIdByEmail(input.email);
        return { firebaseUid: id ?? "" };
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
