import { Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
      {Array.from({ length: 8 }).map((_, i) => (
        <div key={i} className="aspect-square relative overflow-hidden rounded-lg">
          <Skeleton className="w-full h-full" />
        </div>
      ))}
    </div>
  );
}
