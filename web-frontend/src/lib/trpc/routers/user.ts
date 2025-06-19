import { FirestoreAdapter } from "@/lib/firebase-admin";
import type { User } from "next-auth";
import { z } from "zod";
import { publicProcedure, router } from "../server";

const adapter = FirestoreAdapter();

const userSchema = z.object({
  id: z.string(),
  name: z.string().nullish(),
  email: z.string().email("Invalid email address"),
  image: z.string().url().nullish(),
});

export const userRouter = router({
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
