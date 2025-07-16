import { Button } from "@/components/ui/button";
import { GenerateImageDto } from "@/types/image-gen";
import { Sparkles } from "lucide-react";
import { UseFormReturn } from "react-hook-form";

const PROMPTS = [
  "A full-body photograph of a smiling female model with flowing brown hair, wearing a yellow sundress and walking through a lush green field of blooming wildflowers during a bright, sunny afternoon.",
  "A detailed close-up portrait of a handsome male model with a well-groomed beard and intense eyes, wearing a classic blue denim jacket over a white t-shirt, set against a rustic, weathered wooden wall.",
  "A dynamic group shot of three diverse models—one Black, one Asian, one Hispanic—laughing and interacting naturally on a bustling city street corner, with blurred yellow taxis and skyscrapers in the background.",
  "A powerful shot of a confident female model in a sharply tailored navy blue business suit, standing authoritatively in a sleek, modern office with floor-to-ceiling windows overlooking a city skyline.",
  "An action shot of a fit male model in black athletic shorts and a tank top, jogging along a sandy beach at sunrise, with golden light reflecting off the water and casting long shadows.",
  "A high-fashion, avant-garde studio photograph of a model wearing a dramatic, sculptural red gown with intricate details, posing against a stark, seamless white background to emphasize the outfit's design.",
  "A candid, natural-light photo of a female model with curly hair, sitting at an outdoor cafe, smiling as she sips a latte, with the soft morning light filtering through the leaves of an overhead tree.",
  "A retro-style photograph of a glamorous model in a 1950s-inspired, high-waisted polka-dot swimsuit, lounging on a diving board by a crystal-clear swimming pool, with vintage patio furniture in the background.",
  "A soft, intimate portrait of a young female model with a constellation of freckles across her nose and cheeks, looking directly at the camera with a gentle expression, illuminated by warm, natural window light.",
  "An elegant, wide-angle shot of a model in a breathtaking, floor-length silver formal gown, gracefully descending a grand, sweeping staircase in a luxurious ballroom with chandeliers and ornate decorations.",
  "An edgy, urban-style photograph of a male model in a worn black leather jacket, jeans, and boots, leaning casually against a gritty, graffiti-covered brick wall in a city alleyway.",
  "A vibrant studio portrait of a model with electric blue and pink hair, styled in a futuristic way, with bold, geometric makeup and dramatic lighting that casts colorful shadows.",
  "A romantic, sun-drenched photograph of a loving couple of models in elegant wedding attire, holding hands and walking through a picturesque garden with blooming roses and a stone pathway.",
  "A cozy, atmospheric shot of a model wearing a chunky, oversized knit sweater, curled up in a comfortable armchair and reading a book by the warm, flickering light of a stone fireplace.",
  "A dramatic profile shot of a model's face, showcasing intricate, artistic makeup with metallic and jewel-toned accents, with sharp, high-contrast lighting to highlight the details.",
  "A cool, dynamic photograph of a model in a trendy streetwear outfit—baggy pants, a graphic hoodie, and sneakers—posing in a gritty, urban environment with concrete structures and chain-link fences.",
  "A classic, powerful black and white portrait of a model with a strong, serious expression, looking directly into the lens, with dramatic side-lighting that sculpts the facial features.",
  "A vibrant, sun-soaked photo of a model in a flowing, bohemian-style maxi dress and floppy hat, dancing joyfully at a lively music festival with a crowd and stage lights in the background.",
  "A detailed, macro shot of a model's elegantly manicured hands, adorned with multiple intricate silver rings and bracelets, resting on a piece of dark, textured fabric.",
  "A futuristic, cinematic photograph of a model in a sleek, metallic silver outfit, standing in a rain-slicked, neon-lit cityscape at night, with holographic signs and flying vehicles in the background.",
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
