import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Catalog Generation - Videos"
      description="Create videos for your product catalog by providing a script and product details."
      sections={["Made by You", "Samples"]}
      aspect_ratio="aspect-video"
    />
  );
}
