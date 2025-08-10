import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Virtual Try-on"
      description="Allow customers to virtually try on your products by uploading a model image and selecting a clothing item."
      sections={["Made by You", "Samples"]}
      aspect_ratio="aspect-[3/4]"
    />
  );
}
