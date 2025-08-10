import { TitleBar } from "@/components/title-bar";
import { Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <>
      <TitleBar
        title="Advertising Creative - Images"
        description="Create compelling image ads for your campaigns by providing a product and a brief."
      />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
        {Array.from({ length: 3 }).map((_, i) => (
          <Skeleton className="w-full h-96" key={i} />
        ))}
      </div>
    </>
  );
}
