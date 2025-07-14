"use client";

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
import { Textarea } from "@/components/ui/textarea";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

const formSchema = z.object({
  prompt: z.string().min(3),
  number_of_scenes: z.coerce.number<number>().min(2).max(8),
});
type FormSchema = z.infer<typeof formSchema>;

export default function VideoAdsForm() {
  const [generatedImages, setGeneratedImages] = useState<string[]>([]);
  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      prompt: "",
      number_of_scenes: 4,
    },
  });

  async function onSubmit(data: FormSchema) {
    console.log(data);
  }

  return (
    <div className="flex flex-col gap-12">
      <Dialog
        open={generatedImages.length > 0}
        onOpenChange={() => setGeneratedImages([])}
      >
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>Generated Images</DialogTitle>
          </DialogHeader>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {generatedImages.map((image, idx) => (
              <Image
                key={idx}
                src={image}
                alt={`Generated image ${idx + 1}`}
                draggable={false}
                width={512}
                height={512}
              />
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
              name="prompt"
              render={({ field, fieldState }) => (
                <FormItem>
                  <div className="flex items-center justify-between">
                    <FormLabel>What is your ad about?</FormLabel>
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
