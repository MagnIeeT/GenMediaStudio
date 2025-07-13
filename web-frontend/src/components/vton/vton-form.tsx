"use client";

import { Button } from "@/components/ui/button";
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
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod";

const formSchema = z.object({
  model: z.string(),
  clothing_image: z.any(),
});
type FormSchema = z.infer<typeof formSchema>;

export default function VtonForm() {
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
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Model</FormLabel>
                  <FormControl>
                    <Input placeholder="Model 1" {...field} />
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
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
