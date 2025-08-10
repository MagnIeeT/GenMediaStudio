import BrandKitItem from "@/components/brand-kit/brand-kit-item";
import { NonIdealState } from "@/components/ui/non-ideal-state";
import { trpc } from "@/trpc/server";
import { Frame } from "lucide-react";

export default async function BrandKits() {
  const brandKits = await trpc.brandKit.getBrandKits({});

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
      {brandKits.map((brand_kit, i) => (
        <BrandKitItem brand_kit={brand_kit} key={i} />
      ))}
    </div>
  );
}
