import { api } from "@/lib/api";
import { createTRPCRouter, privateProcedure } from "@/trpc/init";
import { brandKitSchema } from "@/types/brand-kit";
import { z } from "zod/v4";

export const brandKitRouter = createTRPCRouter({
  getBrandKits: privateProcedure
    .input(
      z.object({
        page: z.number().optional(),
        pageSize: z.number().optional(),
      })
    )
    .query(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team found");
      }
      return await api.brandKits.list(
        ctx.session.metadata.activeTeamId,
        input.page,
        input.pageSize
      );
    }),
  getBrandKit: privateProcedure
    .input(z.object({ id: z.string() }))
    .query(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team found");
      }
      return await api.brandKits.getById(
        ctx.session.metadata.activeTeamId,
        input.id
      );
    }),
  createBrandKit: privateProcedure
    .input(brandKitSchema)
    .mutation(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team found");
      }
      return await api.brandKits.create(
        ctx.session.metadata.activeTeamId,
        input
      );
    }),
  updateBrandKit: privateProcedure
    .input(z.object({ id: z.string(), data: brandKitSchema }))
    .mutation(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team found");
      }
      return await api.brandKits.update(
        ctx.session.metadata.activeTeamId,
        input.id,
        {
          id: input.id,
          ...input.data,
        }
      );
    }),
  deleteBrandKit: privateProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team found");
      }
      await api.brandKits.deleteById(
        ctx.session.metadata.activeTeamId,
        input.id
      );
      return { success: true };
    }),
  extractFromUrl: privateProcedure
    .input(z.object({ url: z.string() }))
    .mutation(async ({ input }) => {
      return await api.brandKits.extractFromUrl(input.url);
    }),
});

export type BrandKitRouter = typeof brandKitRouter;
