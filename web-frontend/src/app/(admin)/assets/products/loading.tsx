import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Products"
      description="Manage your products and clothing items."
      sections={["Your Products", "Samples"]}
    />
  );
}
