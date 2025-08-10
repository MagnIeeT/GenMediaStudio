import { auth } from "@/lib/auth";
import { initTRPC, TRPCError } from "@trpc/server";
import { cookies } from "next/headers";
import SuperJSON from "superjson";

export async function createContext() {
  const session = await auth();
  const teamStateCookie = (await cookies()).get("team_state")?.value;
  const teamId = teamStateCookie ? JSON.parse(teamStateCookie).id : null;
  return { session, teamId };
}
export type Context = Awaited<ReturnType<typeof createContext>>;

const t = initTRPC.context<Context>().create({
  transformer: SuperJSON,
});
export const middleware = t.middleware;
export const createTRPCRouter = t.router;
export const createCallerFactory = t.createCallerFactory;

const isAuthed = middleware(({ ctx, next }) => {
  if (!ctx.session?.user) {
    throw new TRPCError({ code: "UNAUTHORIZED" });
  }
  return next({ ctx });
});

export const publicProcedure = t.procedure;
export const privateProcedure = t.procedure.use(isAuthed);
