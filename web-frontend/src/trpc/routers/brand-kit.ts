import { api } from "@/lib/api";
import { createTRPCRouter, privateProcedure } from "@/trpc/init";
import { brandKitSchema } from "@/types/brand-kit";
import { z } from "zod";

export const brandKitRouter = createTRPCRouter({
  getBrandKits: privateProcedure.query(async () => {
    return await api.brandKits.list();
  }),
  getBrandKit: privateProcedure
    .input(z.object({ id: z.string() }))
    .query(async ({ input }) => {
      return await api.brandKits.getById(input.id);
    }),
  createBrandKit: privateProcedure
    .input(brandKitSchema)
    .mutation(async ({ input }) => {
      return await api.brandKits.create(input);
    }),
  updateBrandKit: privateProcedure
    .input(z.object({ id: z.string(), data: brandKitSchema }))
    .mutation(async ({ input }) => {
      return await api.brandKits.update(input.id, {
        id: input.id,
        ...input.data,
      });
    }),
  deleteBrandKit: privateProcedure
    .input(z.object({ id: z.string() }))
    .mutation(async ({ input }) => {
      await api.brandKits.deleteById(input.id);
      return { success: true };
    }),
  extractFromUrl: privateProcedure
    .input(z.object({ url: z.string() }))
    .mutation(async ({ input }) => {
      return await api.brandKits.extractFromUrl(input.url);
    }),
});

export type BrandKitRouter = typeof brandKitRouter;
