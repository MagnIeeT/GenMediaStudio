import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { trpc } from "@/trpc/server";
import { Frame } from "lucide-react";

export default async function BrandKits() {
  const brandKits = await trpc.brandKit.getBrandKits();

  if (brandKits.length === 0) {
    return (
      <div className="flex items-center justify-center h-full">
        <NonIdealState
          icon={<Frame className="w-16 h-16 text-muted-foreground" />}
          title="No Brand Kits Yet"
          description="You haven't created any brand kits yet. Get started by creating a new one."
          action={{
            label: "Create Brand Kit",
            href: "/brand-kit/new",
          }}
        />
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
      {brandKits.map((brand_kit) => (
        // A card showing colors preview on top and title at the bottom
        <Card key={brand_kit.id} className="w-full h-72 flex flex-col pt-0">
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
            <Button variant="outline" className="flex flex-grow">
              Edit
            </Button>
            {/* Delete button */}
            <Button variant="destructive" className="flex flex-grow">
              Delete
            </Button>
          </CardFooter>
        </Card>
      ))}
    </div>
  );
}
