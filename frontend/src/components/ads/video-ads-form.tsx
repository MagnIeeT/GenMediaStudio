"use client";

import { generateScenesAction } from "@/actions/video-ads";
import { Button } from "@/components/ui/button";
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
import { useVideoAdsStore } from "@/store/video-ads";
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";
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
  const { formData, setFormData, setScenes, setActiveTab } = useVideoAdsStore();
  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: formData,
  });

  async function onSubmit(data: FormSchema) {
    setFormData(data);
    const result = await generateScenesAction(data);
    if (result) {
      setScenes(result.scenes);
      setActiveTab("edit");
    }
  }

  return (
    <div className="flex flex-col gap-12">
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
                      disabled={form.formState.isSubmitting}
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
                    <Input
                      disabled={form.formState.isSubmitting}
                      type="number"
                      min={2}
                      max={8}
                      {...field}
                    />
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
                    disabled={form.formState.isSubmitting}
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
