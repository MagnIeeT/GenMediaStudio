"use client";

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
import models from "@/data/prebuilt_input_models_vton.json";
import { zodResolver } from "@hookform/resolvers/zod";
import Image from "next/image";
import { useMemo } from "react";
import { useForm } from "react-hook-form";
import { z } from "zod";

const formSchema = z.object({
  model: z.string(),
  clothing_image: z.any(),
});
type FormSchema = z.infer<typeof formSchema>;

export default function VtonForm() {
  const randomModels = useMemo(() => {
    const shuffled = [...models.models].sort(() => 0.5 - Math.random());
    return shuffled.slice(0, 16);
  }, []);

  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      model: "",
      clothing_image: "",
    },
  });

  function onSubmit(data: FormSchema) {
    console.log(data);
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
                              src={model.image.signed_uri}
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
              name="clothing_image"
              render={({ field }) => (
                <FormItem>
                  <FormLabel>Clothing Image</FormLabel>
                  <FormControl>
                    <FileUploader
                      onUpload={(file) => field.onChange(file)}
                      value={field.value}
                    />
                  </FormControl>
                </FormItem>
              )}
            />
          </div>
          <div className="flex gap-2 justify-end">
            <Button variant="destructive" type="reset">
              Reset
            </Button>
            <Button disabled={!form.formState.isValid} type="submit">
              Save
            </Button>
          </div>
        </form>
      </Form>
    </div>
  );
}
