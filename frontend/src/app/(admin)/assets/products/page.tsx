import ProductList from "@/components/products/product-list";
import { TitleBar } from "@/components/title-bar";
import { EntityImage } from "@/components/ui/entity-image";
import { Fab } from "@/components/ui/fab";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import ctx_products from "@/data/prebuilt_input_products_recontextualization.json";
import clothing from "@/data/prebuilt_input_products_vton.json";
import { trpc } from "@/trpc/server";
import { Plus, ShoppingBag } from "lucide-react";
import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
  title: "Products",
};

export default async function Page() {
  const products = await trpc.products.list();
  const hasProducts = products.length > 0;

  return (
    <>
      <TitleBar
        title="Products"
        description="Manage your products and clothing items."
      />
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Your Products</h2>
        </div>
        {hasProducts ? (
          <ProductList products={products} />
        ) : (
          <div className="flex items-center justify-center h-full">
            <NonIdealState
              icon={<ShoppingBag className="w-16 h-16 text-muted-foreground" />}
              title="No Products Yet"
              description="You don't have any products yet. Get started by adding one."
              action={{
                label: "Add Product",
                href: "/assets/products/new",
              }}
            />
          </div>
        )}
      </div>
      <div className="mb-8">
        <div className="mb-4">
          <h2 className="text-3xl font-semibold">Samples</h2>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
          {[...ctx_products.products, ...clothing.products].map((product) => (
            <Link key={product.id} href={`/assets/products/${product.id}`}>
              <div className="aspect-square relative overflow-hidden rounded-lg">
                <EntityImage
                  src={product.image.signed_url}
                  alt={product.name}
                  draggable={false}
                  fill
                  className="object-cover transition-transform duration-300 ease-in-out hover:scale-110"
                />
              </div>
            </Link>
          ))}
        </div>
      </div>
      <Fab href="/assets/products/new" tooltip="New Product">
        <Plus />
      </Fab>
    </>
  );
}
