import { Button } from "@/components/ui/button";
import { GenerateImageDto } from "@/types/image-gen";
import { Sparkles } from "lucide-react";
import { UseFormReturn } from "react-hook-form";

const PROMPTS = [
  "A majestic lion wearing a crown, sitting on a throne on top of a mountain.",
  "A futuristic city with flying cars and holographic advertisements.",
  "A serene Japanese garden with a koi pond and cherry blossom trees.",
  "A whimsical forest with glowing mushrooms and talking animals.",
  "A steampunk-inspired submarine exploring the depths of the ocean.",
  "An astronaut playing a guitar on the moon, with Earth in the background.",
  "A portrait of a robot with human-like emotions, painted in the style of Van Gogh.",
  "A delicious-looking pizza with toppings that are planets and stars.",
  "A cute red panda wearing a chef's hat, cooking in a kitchen.",
  "A surreal landscape where the sky is made of swirling galaxies.",
  "A cozy, dimly lit bookstore with shelves overflowing with ancient books and a cat napping on a armchair.",
  "A fantastical treehouse village nestled in the canopy of an enormous, ancient tree.",
  "A bustling alien marketplace filled with exotic creatures and strange goods.",
  "A knight in shining armor riding a unicorn through a field of wildflowers.",
  "A wizard's laboratory filled with bubbling potions, ancient scrolls, and magical artifacts.",
  "A serene underwater scene with colorful coral reefs and schools of tropical fish.",
  "A majestic dragon soaring over a medieval castle at sunset.",
  "A playful otter juggling glowing orbs in a clear river.",
  "A futuristic robot barista serving coffee in a sleek, minimalist cafe.",
  "A vibrant, abstract painting of sound waves and music notes.",
];

function handleFeelingLucky(form: UseFormReturn<GenerateImageDto>) {
  const randomPrompt = PROMPTS[Math.floor(Math.random() * PROMPTS.length)];
  form.setValue("prompt", randomPrompt, { shouldValidate: true });
}

export default function FeelingLuckyBtn({
  form,
}: {
  form: UseFormReturn<GenerateImageDto>;
}) {
  return (
    <Button
      onClick={() => handleFeelingLucky(form)}
      size="sm"
      type="button"
      variant="ghost"
    >
      <Sparkles className="mr-1 size-4 text-blue-500" />
      <span>I am feeling lucky!</span>
    </Button>
  );
}
