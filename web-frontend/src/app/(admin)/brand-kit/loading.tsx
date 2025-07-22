import { TitleBar } from "@/components/title-bar";
import { Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <>
      <TitleBar
        title="Brand Kit"
        description="The brand kit contains all the assets you need to represent your brand, including color palette, logo set, and font styles."
      />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
        {Array.from({ length: 3 }).map((_, i) => (
          <Skeleton className="w-full h-72" key={i} />
        ))}
      </div>
    </>
  );
}
