import { createTRPCRouter } from "@/trpc/init";
import { brandKitRouter } from "@/trpc/routers/brand-kit";
import { userRouter } from "@/trpc/routers/user";

export const appRouter = createTRPCRouter({
  brandKit: brandKitRouter,
  user: userRouter,
});

export type AppRouter = typeof appRouter;
