import { FirestoreAdapter } from "@/lib/firebase-admin";
import { createTRPCRouter, privateProcedure } from "@/trpc/init";
import { Product } from "@/types/products";
import { z } from "zod";

export const productsRouter = createTRPCRouter({
  create: privateProcedure
    .input(
      z.object({
        name: z.string(),
        description: z.string().optional(),
        image: z.string(),
      })
    )
    .mutation(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team ID");
      }
      const db = FirestoreAdapter();
      const product: Product = {
        name: input.name,
        prompt: input.description ?? "",
        image: {
          signed_url: input.image,
          gcs_uri: "",
        },
        aspect_ratio: "1:1",
      };
      const productId = await db.createProduct(
        ctx.session.metadata.activeTeamId,
        product
      );
      return productId;
    }),
  list: privateProcedure.query(async ({ ctx }) => {
    if (!ctx.session?.metadata?.activeTeamId) {
      throw new Error("No active team ID");
    }
    const db = FirestoreAdapter();
    const products = await db.getProducts(ctx.session.metadata.activeTeamId);
    return products;
  }),
  get: privateProcedure
    .input(z.object({ id: z.string() }))
    .query(async ({ ctx, input }) => {
      if (!ctx.session?.metadata?.activeTeamId) {
        throw new Error("No active team ID");
      }
      const db = FirestoreAdapter();
      const product = await db.getProduct(
        ctx.session.metadata.activeTeamId,
        input.id
      );
      return product;
    }),
});
