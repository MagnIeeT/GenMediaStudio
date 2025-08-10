import LoadingLayout from "@/components/loading-layout";

export default function Loading() {
  return (
    <LoadingLayout
      title="Virtual Try-on Models"
      description="The models for your virtual try-on images."
      sections={["Made by You", "Samples"]}
    />
  );
}
