import { TitleBar } from "@/components/title-bar";
import { Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  return (
    <div className="container flex flex-col flex-1 gap-6 px-6 py-8 sm:px-10 lg:px-12">
      <TitleBar
        title="Templates"
        description="Create templates to guide your AI generations, ensuring consistent style and content."
      />
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-8">
        {Array.from({ length: 3 }).map((_, i) => (
          <Skeleton className="w-full h-96" key={i} />
        ))}
      </div>
    </div>
  );
}
