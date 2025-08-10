import { createTRPCRouter } from "@/trpc/init";
import { brandKitRouter } from "@/trpc/routers/brand-kit";
import { productsRouter } from "@/trpc/routers/products";
import { teamRouter } from "@/trpc/routers/team";
import { userRouter } from "@/trpc/routers/user";

export const appRouter = createTRPCRouter({
  brandKit: brandKitRouter,
  products: productsRouter,
  team: teamRouter,
  user: userRouter,
});

export type AppRouter = typeof appRouter;
