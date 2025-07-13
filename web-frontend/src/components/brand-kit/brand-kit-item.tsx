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
import { useState } from "react";

export default function BrandKitItem({ brand_kit }: { brand_kit: BrandKit }) {
  const mutation = trpc.brandKit.deleteBrandKit.useMutation();
  const [deleting, setDeleting] = useState(false);
  async function handleDelete() {
    setDeleting(true);
    return mutation.mutate(
      { id: brand_kit.id },
      {
        onSettled() {
          setDeleting(false);
        },
      }
    );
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
        <Button className="flex flex-1" variant="outline">
          Edit
        </Button>
        {/* Delete button */}
        <Button
          className="flex flex-1"
          disabled={deleting}
          onClick={handleDelete}
          variant="destructive"
        >
          {deleting ? "Deleting..." : "Delete"}
        </Button>
      </CardFooter>
    </Card>
  );
}
