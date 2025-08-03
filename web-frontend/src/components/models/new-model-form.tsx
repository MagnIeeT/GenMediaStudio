"use client";

import { generateImageAction } from "@/actions/image-gen";
import { saveModelAction } from "@/actions/model";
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
import { cn } from "@/lib/utils";
import { GenerateImageDto, GenerateImageResponse } from "@/types/image-gen";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import { useRouter } from "next/navigation";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod/v4";
import FeelingLuckyBtn from "./feeling-lucky-btn";

const modelGenerationSchema = z.object({
  model: z.enum(["imagen4", "imagen4-ultra", "imagen-fast"]),
  name: z.string().min(3),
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
  const router = useRouter();
  const [generatedImages, setGeneratedImages] =
    useState<GenerateImageResponse | null>(null);
  const [selectedImage, setSelectedImage] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const form = useForm<ModelGenerationDto>({
    resolver: zodResolver(modelGenerationSchema),
    defaultValues: {
      name: "",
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
    const newPrompt =
      `${data.gender}, ${data.ethnicity}, age ${data.age}, ${data.hair_color} ${data.hair_style} hair, ${data.eye_color} eyes, ${data.face_shape} face shape, ${data.prompt}`.trim();
    const resp = await generateImageAction({
      prompt: newPrompt,
      model: data.model,
      person_generation: "allow_adult",
      safety_filter_level: "block_medium_and_above",
      number_of_images: 2,
    });
    if (resp?.generated_images && resp.generated_images.length > 0) {
      setGeneratedImages(resp);
    }
  }

  async function handleSave() {
    if (!selectedImage) return;

    const image = generatedImages?.generated_images?.find(
      (img) => img.signed_url === selectedImage
    );
    if (!image) return;

    setIsSaving(true);
    try {
      await saveModelAction({
        name: form.getValues("name"),
        prompt: form.getValues("prompt"),
        image: {
          gcs_uri: image.gcs_uri,
          signed_url: image.signed_url,
        },
        aspect_ratio: "1:1",
      });
      setGeneratedImages(null);
      setSelectedImage(null);
      form.reset();
      router.push("/assets/models");
    } catch (error) {
      console.error(error);
      toast("Oops! Something went wrong.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <div className="flex flex-col gap-12">
      <Dialog
        open={generatedImages !== null}
        onOpenChange={() => setGeneratedImages(null)}
      >
        <DialogContent className="sm:max-w-2xl">
          <DialogHeader>
            <DialogTitle>Generated Images</DialogTitle>
          </DialogHeader>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {generatedImages?.generated_images?.map((image, idx) => (
              <Image
                key={idx}
                src={image.signed_url}
                alt={`Generated image ${idx + 1}`}
                draggable={false}
                width={512}
                height={512}
                className={cn("cursor-pointer", {
                  "border-4 border-blue-500":
                    selectedImage === image.signed_url,
                })}
                onClick={() => setSelectedImage(image.signed_url)}
              />
            ))}
          </div>
          <DialogFooter>
            <Button
              variant="destructive"
              onClick={() => {
                setGeneratedImages(null);
                setSelectedImage(null);
              }}
            >
              Close
            </Button>
            <Button disabled={!selectedImage || isSaving} onClick={handleSave}>
              {isSaving ? "Saving..." : "Save"}
            </Button>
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
              name="name"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Name</FormLabel>
                  <FormControl>
                    <Input
                      placeholder="e.g. 'Summer Campaign Model'"
                      {...field}
                    />
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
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
