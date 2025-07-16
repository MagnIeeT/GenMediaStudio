"use client";

import { generateImageAction } from "@/actions/image-gen";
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
import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import { GenerateImageDto } from "@/types/image-gen";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";
import FeelingLuckyBtn from "./feeling-lucky-btn";

const modelGenerationSchema = z.object({
  model: z.enum(["imagen4", "imagen4-ultra", "imagen-fast"]),
  prompt: z.string().min(3),
  gender: z.string(),
  ethnicity: z.string(),
  age: z.string(),
  hair_color: z.string(),
  hair_style: z.string(),
  eye_color: z.string(),
  face_shape: z.string(),
});

export type ModelGenerationDto = z.infer<typeof modelGenerationSchema>;

const MODELS: Record<GenerateImageDto["model"], string> = {
  "imagen-fast": "Imagen 4 Fast",
  imagen4: "Imagen 4",
  "imagen4-ultra": "Imagen 4 Ultra",
};

export default function ImageGenForm() {
  const [generatedImages, setGeneratedImages] = useState<string[]>([]);
  const form = useForm<ModelGenerationDto>({
    resolver: zodResolver(modelGenerationSchema),
    defaultValues: {
      prompt: "",
      model: "imagen-fast",
      gender: "woman",
      ethnicity: "caucasian",
      age: "18-25",
      hair_color: "blonde",
      hair_style: "long",
      eye_color: "blue",
      face_shape: "oval",
    },
  });

  async function onSubmit(data: ModelGenerationDto) {
    const prompt =
      `${data.gender}, ${data.ethnicity}, age ${data.age}, ${data.hair_color} ${data.hair_style} hair, ${data.eye_color} eyes, ${data.face_shape} face shape, ${data.prompt}`.trim();
    const resp = await generateImageAction({
      prompt,
      model: data.model,
      person_generation: "allow_adult",
      safety_filter_level: "block_medium_and_above",
    });
    if (resp?.generated_images && resp.generated_images.length > 0) {
      setGeneratedImages(resp.generated_images.map((img) => img.signed_url));
    }
    form.reset();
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
                    <FormLabel>Prompt</FormLabel>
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
              name="model"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Model</FormLabel>
                  <FormControl>
                    <Select
                      onValueChange={field.onChange}
                      defaultValue={field.value}
                    >
                      <SelectTrigger className="w-full">
                        <SelectValue placeholder="Select a model" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectGroup>
                          {modelGenerationSchema.shape.model.options.map(
                            (option) => (
                              <SelectItem key={option} value={option}>
                                {MODELS[option]}
                              </SelectItem>
                            )
                          )}
                        </SelectGroup>
                      </SelectContent>
                    </Select>
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <FormField
                control={form.control}
                name="gender"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Gender</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select a gender" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            <SelectItem value="man">Man</SelectItem>
                            <SelectItem value="woman">Woman</SelectItem>
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="ethnicity"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Ethnicity</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select an ethnicity" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            <SelectItem value="caucasian">Caucasian</SelectItem>
                            <SelectItem value="asian">Asian</SelectItem>
                            <SelectItem value="african">African</SelectItem>
                            <SelectItem value="hispanic">Hispanic</SelectItem>
                            <SelectItem value="middle-eastern">
                              Middle Eastern
                            </SelectItem>
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <FormField
                control={form.control}
                name="age"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Age</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select an age range" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            <SelectItem value="18-25">18-25</SelectItem>
                            <SelectItem value="26-35">26-35</SelectItem>
                            <SelectItem value="36-45">36-45</SelectItem>
                            <SelectItem value="46-55">46-55</SelectItem>
                            <SelectItem value="56+">56+</SelectItem>
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="hair_color"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Hair Color</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select a hair color" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            <SelectItem value="blonde">Blonde</SelectItem>
                            <SelectItem value="brunette">Brunette</SelectItem>
                            <SelectItem value="black">Black</SelectItem>
                            <SelectItem value="red">Red</SelectItem>
                            <SelectItem value="gray">Gray</SelectItem>
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
            </div>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <FormField
                control={form.control}
                name="hair_style"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Hair Style</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select a hair style" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            <SelectItem value="long">Long</SelectItem>
                            <SelectItem value="short">Short</SelectItem>
                            <SelectItem value="curly">Curly</SelectItem>
                            <SelectItem value="straight">Straight</SelectItem>
                            <SelectItem value="wavy">Wavy</SelectItem>
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="eye_color"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Eye Color</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select an eye color" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            <SelectItem value="blue">Blue</SelectItem>
                            <SelectItem value="brown">Brown</SelectItem>
                            <SelectItem value="green">Green</SelectItem>
                            <SelectItem value="hazel">Hazel</SelectItem>
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
            </div>
            <FormField
              control={form.control}
              name="face_shape"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Face Shape</FormLabel>
                  <FormControl>
                    <Select
                      onValueChange={field.onChange}
                      defaultValue={field.value}
                    >
                      <SelectTrigger className="w-full">
                        <SelectValue placeholder="Select a face shape" />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectGroup>
                          <SelectItem value="oval">Oval</SelectItem>
                          <SelectItem value="round">Round</SelectItem>
                          <SelectItem value="square">Square</SelectItem>
                          <SelectItem value="heart">Heart</SelectItem>
                        </SelectGroup>
                      </SelectContent>
                    </Select>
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
