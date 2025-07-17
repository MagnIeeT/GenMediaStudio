import { TitleBar } from "@/components/title-bar";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

export default function LoadingLayout({
  title,
  description,
  sections,
  aspect_ratio = "aspect-square",
}: {
  title: string;
  description: string;
  sections: string[];
  aspect_ratio?: string;
}) {
  return (
    <>
      <TitleBar title={title} description={description} />
      {sections.map((header, j) => (
        <div className="mb-8" key={j}>
          <div className="mb-4">
            <h2 className="text-3xl font-semibold">{header}</h2>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-4">
            {Array.from({ length: 8 }).map((_, i) => (
              <div
                key={i}
                className={cn(
                  "relative overflow-hidden rounded-lg",
                  aspect_ratio
                )}
              >
                <Skeleton className="w-full h-full" />
              </div>
            ))}
          </div>
        </div>
      ))}
    </>
  );
}
