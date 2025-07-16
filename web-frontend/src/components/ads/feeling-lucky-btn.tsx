"use client";

import { Button } from "@/components/ui/button";
import { Sparkles } from "lucide-react";
import { UseFormReturn } from "react-hook-form";
import { toast } from "sonner";
import { FormSchema } from "./video-ads-form";

const PROMPTS = [
  "A heartwarming story of a lost puppy finding its way home, just in time for Christmas.",
  "A hilarious montage of people trying and failing to assemble a complicated piece of furniture, until they discover our new one-click assembly tool.",
  "A dramatic and emotional journey of a young athlete training for the Olympics, fueled by our energy drink.",
  "A whimsical and magical adventure of a child who discovers a secret world in their backyard, with our new toy as their guide.",
  "A sleek and futuristic showcase of a new electric car, driving through a neon-lit city at night.",
  "A cooking show parody where a famous chef comically struggles to cook a simple meal without our new kitchen gadget.",
  "A time-lapse video of a flower blooming, with our new fertilizer making it grow faster and more vibrant than the others.",
  "A split-screen comparison of a person's life before and after using our new productivity app, showing the stark contrast in their organization and stress levels.",
  "A group of friends on a road trip, with our new snack brand being the star of their adventure.",
  "A mockumentary-style ad about the secret life of garden gnomes, with our new lawnmower being their most feared enemy.",
];

export default function FeelingLuckyBtn({
  form,
}: {
  form: UseFormReturn<FormSchema>;
}) {
  function suggestPrompt() {
    const prompt = PROMPTS[Math.floor(Math.random() * PROMPTS.length)];
    form.setValue("ad_description", prompt, { shouldValidate: true });
    toast.success("A random prompt has been suggested!");
  }

  return (
    <Button
      disabled={form.formState.isSubmitting}
      onClick={suggestPrompt}
      size="sm"
      type="button"
      variant="ghost"
    >
      <Sparkles className="mr-1 size-4 text-blue-500" />
      <span>I&apos;m feeling lucky</span>
    </Button>
  );
}
