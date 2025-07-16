import { Button } from "@/components/ui/button";
import { Sparkles } from "lucide-react";
import { UseFormReturn } from "react-hook-form";
import { ModelGenerationDto } from "./new-model-form";

const PROMPTS = [
  "A person wearing a yellow sundress and walking through a lush green field of blooming wildflowers during a bright, sunny afternoon.",
  "A person wearing a classic blue denim jacket over a white t-shirt, set against a rustic, weathered wooden wall.",
  "A person laughing and interacting naturally on a bustling city street corner, with blurred yellow taxis and skyscrapers in the background.",
  "A person in a sharply tailored navy blue business suit, standing authoritatively in a sleek, modern office with floor-to-ceiling windows overlooking a city skyline.",
  "A person in black athletic shorts and a tank top, jogging along a sandy beach at sunrise, with golden light reflecting off the water and casting long shadows.",
  "A person wearing a dramatic, sculptural red gown with intricate details, posing against a stark, seamless white background to emphasize the outfit's design.",
  "A person sitting at an outdoor cafe, smiling as she sips a latte, with the soft morning light filtering through the leaves of an overhead tree.",
  "A person in a 1950s-inspired, high-waisted polka-dot swimsuit, lounging on a diving board by a crystal-clear swimming pool, with vintage patio furniture in the background.",
  "A person looking directly at the camera with a gentle expression, illuminated by warm, natural window light.",
  "A person in a breathtaking, floor-length silver formal gown, gracefully descending a grand, sweeping staircase in a luxurious ballroom with chandeliers and ornate decorations.",
  "A person in a worn black leather jacket, jeans, and boots, leaning casually against a gritty, graffiti-covered brick wall in a city alleyway.",
  "A person with electric blue and pink hair, styled in a futuristic way, with bold, geometric makeup and dramatic lighting that casts colorful shadows.",
  "A person in elegant wedding attire, holding hands and walking through a picturesque garden with blooming roses and a stone pathway.",
  "A person wearing a chunky, oversized knit sweater, curled up in a comfortable armchair and reading a book by the warm, flickering light of a stone fireplace.",
  "A person's face, showcasing intricate, artistic makeup with metallic and jewel-toned accents, with sharp, high-contrast lighting to highlight the details.",
  "A person in a trendy streetwear outfit—baggy pants, a graphic hoodie, and sneakers—posing in a gritty, urban environment with concrete structures and chain-link fences.",
  "A person with a strong, serious expression, looking directly into the lens, with dramatic side-lighting that sculpts the facial features.",
  "A person in a flowing, bohemian-style maxi dress and floppy hat, dancing joyfully at a lively music festival with a crowd and stage lights in the background.",
  "A person's elegantly manicured hands, adorned with multiple intricate silver rings and bracelets, resting on a piece of dark, textured fabric.",
  "A person in a sleek, metallic silver outfit, standing in a rain-slicked, neon-lit cityscape at night, with holographic signs and flying vehicles in the background.",
];

function handleFeelingLucky(form: UseFormReturn<ModelGenerationDto>) {
  const randomPrompt = PROMPTS[Math.floor(Math.random() * PROMPTS.length)];
  form.setValue("prompt", randomPrompt, { shouldValidate: true });
}

export default function FeelingLuckyBtn({
  form,
}: {
  form: UseFormReturn<ModelGenerationDto>;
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
