import { BRAND_KITS } from "@/config/brand-kits";
import {
  Card,
  CardContent,
  CardFooter,
  CardHeader,
  CardTitle,
} from "../ui/card";
import { Button } from "../ui/button";

export default function BrandKits() {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
      {BRAND_KITS.map((brand_kit) => (
        // A card showing 4 colors preview on top and title at the bottom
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
