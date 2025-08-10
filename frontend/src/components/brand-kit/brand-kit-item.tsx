"use client";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { trpc } from "@/trpc/client";
import { BrandKit } from "@/types/brand-kit";
import Link from "next/link";
import { toast } from "sonner";

export default function BrandKitItem({ brand_kit }: { brand_kit: BrandKit }) {
  const { mutate: deleteBrandkit, isPending: isDeleting } =
    trpc.brandKit.deleteBrandKit.useMutation({
      onSuccess(data, { id }) {
        toast.success(`Brand kit ${id} deleted successfully.`);
      },
    });
  async function handleDelete() {
    return deleteBrandkit({ id: brand_kit.id });
  }
  return (
    <Card className="w-full h-72 flex flex-col pt-0">
      <CardHeader className="w-full flex h-full p-0 rounded-t-xl overflow-clip gap-0">
        <div
          className="w-1/3 h-full"
          style={{ backgroundColor: brand_kit.colors.primary_color }}
        ></div>
        <div
          className="w-1/3 h-full"
          style={{ backgroundColor: brand_kit.colors.secondary_color }}
        ></div>
        <div
          className="w-1/3 h-full"
          style={{ backgroundColor: brand_kit.colors.accent_color }}
        ></div>
      </CardHeader>
      <CardContent className="flex">
        <CardTitle>{brand_kit.name}</CardTitle>
      </CardContent>
      <CardFooter className="w-full flex gap-2">
        {/* Edit button */}
        <Button className="flex flex-1" variant="outline" asChild>
          <Link href={`/brand-kit/${brand_kit.id}/edit`}>Edit</Link>
        </Button>
        {/* Delete button */}
        <Button
          className="flex flex-1"
          disabled={isDeleting}
          onClick={handleDelete}
          variant="destructive"
        >
          {isDeleting ? "Deleting..." : "Delete"}
        </Button>
      </CardFooter>
    </Card>
  );
}
