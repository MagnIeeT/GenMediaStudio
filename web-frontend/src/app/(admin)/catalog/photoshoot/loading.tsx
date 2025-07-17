import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Product Photoshoot"
      description="Change the background of your product images to create professional-looking photoshoots."
      sections={["Made by You", "Samples"]}
    />
  );
}
