import { api } from "@/lib/api";
import { createTRPCRouter, privateProcedure } from "@/trpc/init";
import { z } from "zod";

const brandKitSchema = z.object({
  name: z.string(),
  colors: z.object({
    primary_color: z.string(),
    secondary_color: z.string(),
    accent_color: z.string(),
  }),
  logo_set: z.object({
    horizontal_dark: z.string(),
    horizontal_light: z.string(),
    vertical_dark: z.string(),
    vertical_light: z.string(),
    square_dark: z.string(),
    square_light: z.string(),
  }),
  font_family: z.string(),
  web_source: z.string(),
});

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
});

export type BrandKitRouter = typeof brandKitRouter;
