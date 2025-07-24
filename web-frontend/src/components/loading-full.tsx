import { TitleBar } from "@/components/title-bar";
import { Skeleton } from "@/components/ui/skeleton";

export default function LoadingFullLayout({
  title,
  description,
}: {
  title: string;
  description: string;
}) {
  return (
    <>
      <TitleBar title={title} description={description} />
      <Skeleton className="w-full h-full" />
    </>
  );
}
