import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Product Contextualization"
      description="Place your products in various contexts and environments to create compelling marketing images."
      sections={["Made by You", "Samples"]}
    />
  );
}
