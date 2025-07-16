import { FirestoreAdapter } from "@/lib/firebase-admin";
import {
  createTRPCRouter,
  privateProcedure,
  publicProcedure,
} from "@/trpc/init";
import type { DBUser } from "@/types/user";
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
          activeTeamId: metadata?.activeTeamId,
          firebaseUid: metadata?.id ?? "",
          teams,
        };
      } catch (error) {
        console.error("tRPC getMetadata query failed:", error);
        return {
          activeTeamId: "",
          firebaseUid: "",
          teams: [],
        };
      }
    }),
  login: publicProcedure.input(userSchema).mutation(async ({ input: user }) => {
    try {
      const dbUser = await adapter.getUserByEmail(user.email);
      if (!dbUser) {
        await adapter.createUser(user as DBUser);
      }
      return { isAllowed: true };
    } catch (error) {
      console.error("tRPC login mutation failed:", error);
      return { isAllowed: false };
    }
  }),
  setActiveTeam: privateProcedure
    .input(z.object({ teamId: z.string() }))
    .mutation(async ({ ctx, input }) => {
      try {
        await adapter.updateUser({
          id: ctx.session?.metadata.firebaseUid,
          activeTeamId: input.teamId,
        });
        return { success: true };
      } catch (error) {
        console.error("tRPC setActiveTeam mutation failed:", error);
        return { success: false };
      }
    }),
});
