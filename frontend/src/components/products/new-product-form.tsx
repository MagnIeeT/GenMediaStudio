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
import { Textarea } from "@/components/ui/textarea";
import { trpc } from "@/trpc/client";
import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";

const newProductSchema = z.object({
  name: z.string().min(1, "Name is required"),
  description: z.string().optional(),
  image: z.string(),
});

type NewProductDto = z.infer<typeof newProductSchema>;

export default function NewProductForm() {
  const router = useRouter();
  const form = useForm<NewProductDto>({
    resolver: zodResolver(newProductSchema),
    defaultValues: {
      name: "",
      description: "",
    },
  });

  const { mutate, isPending } = trpc.products.create.useMutation({
    onSuccess: () => {
      router.push(`/assets/products`);
    },
  });

  function onSubmit(data: NewProductDto) {
    mutate(data);
  }

  return (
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
                  <Input placeholder="My new product" {...field} />
                </FormControl>
                <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="description"
            render={({ field, fieldState }) => (
              <FormItem>
                <FormLabel>Description</FormLabel>
                <FormControl>
                  <Textarea
                    placeholder="A brief description of the product"
                    {...field}
                  />
                </FormControl>
                <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
              </FormItem>
            )}
          />
          <FormField
            control={form.control}
            name="image"
            render={({ field, fieldState }) => (
              <FormItem>
                <FormLabel>Image</FormLabel>
                <FormControl>
                  <FileUploader
                    onUpload={(file) => field.onChange(file)}
                    value={field.value}
                  />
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
          <Button disabled={!form.formState.isValid || isPending} type="submit">
            {isPending ? "Creating..." : "Create"}
          </Button>
        </div>
      </form>
    </Form>
  );
}
