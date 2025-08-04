import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Photoshoot"
      description="Create professional-looking photoshoots with your products or models."
      sections={["Made by You", "Samples"]}
    />
  );
}
