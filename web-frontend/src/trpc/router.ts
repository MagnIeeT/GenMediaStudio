import { createTRPCRouter } from "@/trpc/init";
import { brandKitRouter } from "@/trpc/routers/brand-kit";
import { teamRouter } from "@/trpc/routers/team";
import { userRouter } from "@/trpc/routers/user";

export const appRouter = createTRPCRouter({
  brandKit: brandKitRouter,
  team: teamRouter,
  user: userRouter,
});

export type AppRouter = typeof appRouter;
