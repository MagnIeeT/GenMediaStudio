"use client";

import { generateVtonAction } from "@/actions/vton";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { FileUploader } from "@/components/ui/file-uploader";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import models from "@/data/prebuilt_input_models_vton.json";
import clothes from "@/data/prebuilt_input_products_vton.json";
import { GenerateVtonResponse } from "@/types/vton";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";
import { VtonResultsDialog } from "./vton-results-dialog";

const baseSchema = z.object({
  name: z.string().min(1, "Please enter a name for the VTON session."),
  model: z.string().min(1, "Please select a model"),
});

const formSchema = z
  .discriminatedUnion("clothing_source", [
    z.object({
      clothing_source: z.literal("sample"),
      clothing_gcs_uri: z
        .string()
        .min(1, "Please select a sample clothing item."),
    }),
    z.object({
      clothing_source: z.literal("upload"),
      clothing_image: z.string().min(1, "Please upload a clothing image."),
    }),
  ])
  .and(baseSchema);
type FormSchema = z.infer<typeof formSchema>;

const randomModels = [...models.models]
  .sort(() => 0.5 - Math.random())
  .slice(0, 16);

const randomClothes = [...clothes.products]
  .sort(() => 0.5 - Math.random())
  .slice(0, 16);

export default function VtonForm() {
  const [isDialogOpen, setIsDialogOpen] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);

  const [generationRequest, setGenerationRequest] =
    useState<GenerateVtonResponse | null>(null);

  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      name: "",
      model: "",
      clothing_source: "sample",
    },
  });

  const clothingSource = form.watch("clothing_source");

  async function onSubmit(data: FormSchema) {
    setIsGenerating(true);

    const person_image = {
      gcs_uri: data.model,
      mime_type: "image/jpeg",
    };

    let product_image;
    if (data.clothing_source === "sample") {
      product_image = {
        gcs_uri: data.clothing_gcs_uri,
        mime_type: "image/jpeg",
      };
    } else if (data.clothing_source === "upload") {
      const base64 = data.clothing_image;
      const mime_type = base64.split(";")[0].split(":")[1];
      product_image = {
        base64: base64.split(",")[1],
        mime_type,
      };
    }

    if (!product_image) {
      setIsGenerating(false);
      return;
    }

    try {
      const result = await generateVtonAction({
        person_image,
        product_image,
      });
      if (result) {
        setGenerationRequest(result);
        setIsDialogOpen(true);
      }
    } catch (error) {
      console.error(error);
    } finally {
      setIsGenerating(false);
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
              name="name"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Name</FormLabel>
                  <FormControl>
                    <Input placeholder="My VTON" {...field} />
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="model"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Model</FormLabel>
                  <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4">
                    {randomModels.map((model, index) => (
                      <div key={index}>
                        <Card
                          className={`cursor-pointer py-0 overflow-hidden ${
                            field.value === model.image.gcs_uri
                              ? "border-primary opacity-100"
                              : "opacity-50"
                          }`}
                          onClick={() => {
                            field.onChange(model.image.gcs_uri);
                          }}
                        >
                          <div className="relative aspect-square">
                            <Image
                              src={model.image.signed_url}
                              alt={model.name}
                              fill
                              className="object-cover"
                            />
                          </div>
                        </Card>
                      </div>
                    ))}
                  </div>
                  <FormMessage />
                </FormItem>
              )}
            />
            <FormField
              control={form.control}
              name="clothing_source"
              render={({ field }) => (
                <FormItem className="space-y-3">
                  <FormLabel>Clothing</FormLabel>
                  <FormControl>
                    <RadioGroup
                      onValueChange={field.onChange}
                      defaultValue={field.value}
                      className="flex items-center space-x-4"
                    >
                      <div className="flex items-center space-x-2">
                        <RadioGroupItem
                          value="sample"
                          id="clothing_source_sample"
                        />
                        <label
                          htmlFor="clothing_source_sample"
                          className="font-normal cursor-pointer"
                        >
                          Sample clothes
                        </label>
                      </div>
                      <div className="flex items-center space-x-2">
                        <RadioGroupItem
                          value="upload"
                          id="clothing_source_upload"
                        />
                        <label
                          htmlFor="clothing_source_upload"
                          className="font-normal cursor-pointer"
                        >
                          Upload
                        </label>
                      </div>
                    </RadioGroup>
                  </FormControl>
                  <FormMessage />
                </FormItem>
              )}
            />
            {clothingSource === "sample" && (
              <FormField
                control={form.control}
                name="clothing_gcs_uri"
                render={({ field }) => (
                  <FormItem>
                    <div className="grid grid-cols-4 md:grid-cols-6 lg:grid-cols-8 gap-4">
                      {randomClothes.map((clothing, index) => (
                        <div key={index}>
                          <Card
                            className={`cursor-pointer py-0 overflow-hidden ${
                              field.value === clothing.image.gcs_uri
                                ? "border-primary opacity-100"
                                : "opacity-50"
                            }`}
                            onClick={() => {
                              field.onChange(clothing.image.gcs_uri);
                              form.setValue("clothing_image", "");
                            }}
                          >
                            <div className="relative aspect-square">
                              <Image
                                src={clothing.image.signed_url}
                                alt={clothing.name}
                                fill
                                className="object-cover"
                              />
                            </div>
                          </Card>
                        </div>
                      ))}
                    </div>
                    <FormMessage />
                  </FormItem>
                )}
              />
            )}
            {clothingSource === "upload" && (
              <FormField
                control={form.control}
                name="clothing_image"
                render={({ field }) => (
                  <FormItem>
                    <FormControl>
                      <FileUploader
                        onUpload={(base64) => {
                          field.onChange(base64);
                          form.setValue("clothing_gcs_uri", "");
                        }}
                        value={field.value}
                      />
                    </FormControl>
                  </FormItem>
                )}
              />
            )}
          </div>
          <div className="flex gap-2">
            <Button
              type="submit"
              disabled={isGenerating || !form.formState.isValid}
            >
              {isGenerating ? "Generating..." : "Generate"}
            </Button>
          </div>
        </form>
      </Form>

      {generationRequest && (
        <VtonResultsDialog
          open={isDialogOpen}
          onOpenChange={setIsDialogOpen}
          results={generationRequest}
          name={form.getValues("name")}
        />
      )}
    </div>
  );
}
