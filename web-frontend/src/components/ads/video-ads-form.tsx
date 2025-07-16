"use client";

import { generateScenesAction } from "@/actions/video-ads";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { Scene } from "@/types/video-ads";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import FeelingLuckyBtn from "./feeling-lucky-btn";

const themes = [
  "Cinematic",
  "2D Animation",
  "3D Animation",
  "Vibrant",
  "Minimalist",
  "Retro",
  "Futuristic",
];

const formSchema = z.object({
  ad_description: z.string().min(3),
  number_of_scenes: z.coerce.number<number>().min(2).max(8),
  theme: z.enum(themes),
});
export type FormSchema = z.infer<typeof formSchema>;

export default function VideoAdsForm() {
  const [scenes, setScenes] = useState<Scene[]>([]);
  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      ad_description: "",
      number_of_scenes: 4,
      theme: "Cinematic",
    },
  });

  async function onSubmit(data: FormSchema) {
    const result = await generateScenesAction(data);
    if (result) {
      setScenes(result.scenes);
    }
  }

  return (
    <div className="flex flex-col gap-12">
      <Dialog open={scenes.length > 0} onOpenChange={() => setScenes([])}>
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>Generated Scenes</DialogTitle>
          </DialogHeader>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {scenes.map((scene, idx) => (
              <div key={idx} className="flex flex-col gap-2">
                <h3 className="font-semibold">Scene {idx + 1}</h3>
                {scene.generated_image && (
                  <Image
                    src={scene.generated_image.signed_url}
                    alt={`Generated image ${idx + 1}`}
                    draggable={false}
                    width={512}
                    height={512}
                  />
                )}
                <p className="text-sm text-muted-foreground">
                  {scene.audio_narration}
                </p>
              </div>
            ))}
          </div>
          <DialogFooter>
            <Link href="/image-gen">
              <Button variant="destructive">Close</Button>
            </Link>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      <Form {...form}>
        <form
          className="flex flex-col gap-8"
          onReset={() => form.reset()}
          onSubmit={form.handleSubmit(onSubmit)}
        >
          <div className="flex flex-col gap-8 flex-1">
            <FormField
              control={form.control}
              name="ad_description"
              render={({ field, fieldState }) => (
                <FormItem>
                  <div className="flex items-center justify-between">
                    <FormLabel>What is your ad about?</FormLabel>
                    <FeelingLuckyBtn form={form} />
                  </div>
                  <FormControl>
                    <Textarea
                      placeholder="A dog wearing a party hat"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="number_of_scenes"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Number of Scenes</FormLabel>
                  <FormControl>
                    <Input type="number" min={2} max={8} {...field} />
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="theme"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Theme</FormLabel>
                  <Select
                    onValueChange={field.onChange}
                    defaultValue={field.value}
                  >
                    <FormControl>
                      <SelectTrigger>
                        <SelectValue placeholder="Select a theme" />
                      </SelectTrigger>
                    </FormControl>
                    <SelectContent>
                      {themes.map((theme) => (
                        <SelectItem key={theme} value={theme}>
                          {theme}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
          </div>
          <div className="flex gap-2 justify-end">
            <Button variant="destructive" type="reset">
              Reset
            </Button>
            <Button
              disabled={!form.formState.isValid || form.formState.isSubmitting}
              type="submit"
            >
              {form.formState.isSubmitting ? "Generating..." : "Generate"}
            </Button>
          </div>
        </form>
      </Form>
    </div>
  );
}
