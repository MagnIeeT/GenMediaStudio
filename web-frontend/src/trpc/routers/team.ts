import { FirestoreAdapter } from "@/lib/firebase-admin";
import { createTRPCRouter, privateProcedure } from "@/trpc/init";
import { z } from "zod/v4";

const adapter = FirestoreAdapter();

export const teamRouter = createTRPCRouter({
  addUser: privateProcedure
    .input(z.object({ teamId: z.string(), email: z.string().email() }))
    .mutation(async ({ input }) => {
      const { teamId, email } = input;
      const userId = await adapter.getUserIdByEmail(email);
      if (!userId) {
        throw new Error("User not found");
      }
      await adapter.addUserToTeam(userId, teamId);
    }),
  create: privateProcedure
    .input(z.object({ name: z.string(), logo: z.string().nullable() }))
    .mutation(async ({ ctx, input }) => {
      const { session } = ctx;
      const { name, logo } = input;
      const userId = session!.metadata.firebaseUid;

      const teamId = await adapter.createTeam({ name, logo });
      await adapter.addUserToTeam(userId, teamId);
      await adapter.updateUser({ id: userId, activeTeamId: teamId });

      return { teamId };
    }),
  list: privateProcedure.query(async ({ ctx }) => {
    const { session } = ctx;
    const userId = session!.metadata.firebaseUid;
    const user = await adapter.getUser(userId);
    if (!user || !user.teams) return [];
    const teams = await adapter.getTeamsWithMembers(user.teams);
    return teams;
  }),
});
