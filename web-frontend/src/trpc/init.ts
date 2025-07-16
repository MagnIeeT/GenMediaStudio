import { auth } from "@/lib/auth";
import { initTRPC, TRPCError } from "@trpc/server";

export async function createContext() {
  const session = await auth();
  return { session };
}
export type Context = Awaited<ReturnType<typeof createContext>>;

const t = initTRPC.context<Context>().create();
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
