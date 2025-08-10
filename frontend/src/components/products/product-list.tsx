"use client";

import { EntityImage } from "@/components/ui/entity-image";
import { Product } from "@/types/products";
import Link from "next/link";

type ProductListProps = {
  products: (Product & { id: string })[];
};

export default function ProductList({ products }: ProductListProps) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
      {products.map((product) => (
        <Link href={`/assets/products/${product.id}`} key={product.id}>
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
  );
}
