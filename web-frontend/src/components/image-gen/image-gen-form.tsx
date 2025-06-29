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
import {
  Select,
  SelectContent,
  SelectGroup,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Textarea } from "@/components/ui/textarea";
import ApiService from "@/lib/api";
import { GenerateImageDto, generateImageSchema } from "@/types/image-gen";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import Link from "next/link";
import { useState } from "react";
import { useForm } from "react-hook-form";
import FeelingLuckyBtn from "./feeling-lucky-btn";

const MODELS: Record<GenerateImageDto["model"], string> = {
  "imagen-fast": "Imagen 4 Fast",
  imagen4: "Imagen 4",
  "imagen4-ultra": "Imagen 4 Ultra",
};

const PERSON_GENERATION: Record<
  NonNullable<GenerateImageDto["person_generation"]>,
  string
> = {
  dont_allow: "Don't Allow",
  allow_adult: "Allow Adult",
  allow_all: "Allow All",
};

const SAFETY_FILTER_LEVEL: Record<
  NonNullable<GenerateImageDto["safety_filter_level"]>,
  string
> = {
  block_low_and_above: "Block Low and Above",
  block_medium_and_above: "Block Medium and Above",
  block_only_high: "Block Only High",
  block_none: "Block None",
};

export default function ImageGenForm() {
  const [generatedImages, setGeneratedImages] = useState<string[]>([]);
  const form = useForm<GenerateImageDto>({
    resolver: zodResolver(generateImageSchema),
    defaultValues: {
      prompt: "",
      model: "imagen-fast",
      number_of_images: 1,
      aspect_ratio: "1:1",
      negative_prompt: "",
      person_generation: "allow_adult",
      safety_filter_level: "block_medium_and_above",
    },
  });

  async function onSubmit(data: GenerateImageDto) {
    const api = new ApiService();
    const resp = await api.images.generate(data);
    if (resp.generated_images && resp.generated_images.length > 0) {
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
                          {generateImageSchema.shape.model.options.map(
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
                name="number_of_images"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Number of Images</FormLabel>
                    <FormControl>
                      <Input type="number" min={1} max={4} {...field} />
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="aspect_ratio"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Aspect Ratio</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select an aspect ratio" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            {generateImageSchema.shape.aspect_ratio
                              .unwrap()
                              .options.map((option) => (
                                <SelectItem key={option} value={option}>
                                  {option}
                                </SelectItem>
                              ))}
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
              name="negative_prompt"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Negative Prompt</FormLabel>
                  <FormControl>
                    <Textarea
                      placeholder="blurry, low quality"
                      {...field}
                      value={field.value ?? ""}
                    />
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* person_generation and safety_filter_level */}
              <FormField
                control={form.control}
                name="person_generation"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Person Generation</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select an option" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            {generateImageSchema.shape.person_generation
                              .unwrap()
                              .options.map((option) => (
                                <SelectItem key={option} value={option}>
                                  {PERSON_GENERATION[option]}
                                </SelectItem>
                              ))}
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
                name="safety_filter_level"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Safety Filter Level</FormLabel>
                    <FormControl>
                      <Select
                        onValueChange={field.onChange}
                        defaultValue={field.value}
                      >
                        <SelectTrigger className="w-full">
                          <SelectValue placeholder="Select a level" />
                        </SelectTrigger>
                        <SelectContent>
                          <SelectGroup>
                            {generateImageSchema.shape.safety_filter_level
                              .unwrap()
                              .options.map((option) => (
                                <SelectItem key={option} value={option}>
                                  {SAFETY_FILTER_LEVEL[option]}
                                </SelectItem>
                              ))}
                          </SelectGroup>
                        </SelectContent>
                      </Select>
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
            </div>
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
