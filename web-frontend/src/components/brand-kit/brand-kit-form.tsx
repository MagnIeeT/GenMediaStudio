"use client";

import { Button } from "@/components/ui/button";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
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
import { trpc } from "@/trpc/client";
import { BrandKit, brandKitSchema } from "@/types/brand-kit";
import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { z } from "zod/v4";

const aiFormSchema = z.object({
  url: z.url(),
});
type AiFormSchema = z.infer<typeof aiFormSchema>;

type BrandKitFormSchema = z.infer<typeof brandKitSchema>;

type BrandKitFormProps = {
  initialData?: BrandKit;
};

export default function BrandKitForm({ initialData }: BrandKitFormProps) {
  const router = useRouter();
  const aiForm = useForm<AiFormSchema>({
    resolver: zodResolver(aiFormSchema),
    defaultValues: {
      url: "",
    },
  });
  const form = useForm<BrandKitFormSchema>({
    resolver: zodResolver(brandKitSchema),
    defaultValues: initialData || {
      name: "",
      colors: {
        primary_color: "#ff0000",
        secondary_color: "#00ff00",
        accent_color: "#0000ff",
      },
      logo_set: {
        primary_logo: "",
        secondary_logo: "",
      },
      font_family: "",
    },
  });

  const { mutate: createBrandKit, isPending: isCreating } =
    trpc.brandKit.createBrandKit.useMutation({
      onSuccess: () => {
        router.push("/brand-kit");
      },
    });

  const { mutate: updateBrandKit, isPending: isUpdating } =
    trpc.brandKit.updateBrandKit.useMutation({
      onSuccess: () => {
        router.push("/brand-kit");
      },
    });

  const { mutate: extractFromUrl, isPending: isExtracting } =
    trpc.brandKit.extractFromUrl.useMutation({
      onError() {
        toast.error("Oops! Something went wrong.");
      },
      onSuccess(data) {
        if (data) {
          form.setValue("colors", data.colors);
          form.setValue("font_family", data.font_family);
        }
        aiForm.reset();
      },
    });

  function onAiSubmit(data: AiFormSchema) {
    extractFromUrl({ url: data.url });
  }

  function onSubmit(data: BrandKitFormSchema) {
    const payload = {
      ...data,
      web_source: initialData?.web_source || "",
    };
    if (initialData) {
      updateBrandKit({ id: initialData.id, data: payload });
    } else {
      createBrandKit(payload);
    }
  }

  return (
    <div className="flex flex-col gap-12">
      <Form {...aiForm}>
        <Card className="border-purple-900 bg-gradient-to-br from-purple-800 dark:from-purple-950/50 to-pink-800 dark:to-pink-950/50 dark">
          <CardHeader>
            <CardTitle>AI Magic: Extract from URL</CardTitle>
            <CardDescription className="text-white/70">
              Enter a website URL and let AI extract the brand&apos;s color
              palette and font family for you.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form
              className="flex flex-col gap-8"
              onSubmit={aiForm.handleSubmit(onAiSubmit)}
            >
              <FormField
                control={aiForm.control}
                name="url"
                render={({ field, fieldState }) => (
                  <FormItem>
                    <FormLabel>Website URL</FormLabel>
                    <FormControl>
                      <Input placeholder="https://example.com" {...field} />
                    </FormControl>
                    <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                  </FormItem>
                )}
              />
              <Button
                className="bg-purple-400 hover:bg-purple-400/90"
                disabled={!aiForm.formState.isValid || isExtracting}
                type="submit"
              >
                {isExtracting ? "Extracting..." : "Extract"}
              </Button>
            </form>
          </CardContent>
        </Card>
      </Form>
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
                  <FormLabel>Brand Kit Name</FormLabel>
                  <FormControl>
                    <Input placeholder="Brand Kit 1" {...field} />
                  </FormControl>
                  <FormMessage>{fieldState.error?.message ?? ""}</FormMessage>
                </FormItem>
              )}
            />
            <div className="grid grid-cols-1 gap-8 md:grid-cols-3">
              <FormField
                control={form.control}
                name="colors.primary_color"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Primary Color</FormLabel>
                    <FormControl>
                      <Input type="color" {...field} />
                    </FormControl>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="colors.secondary_color"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Secondary Color</FormLabel>
                    <FormControl>
                      <Input type="color" {...field} />
                    </FormControl>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="colors.accent_color"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Accent Color</FormLabel>
                    <FormControl>
                      <Input type="color" {...field} />
                    </FormControl>
                  </FormItem>
                )}
              />
            </div>

            <div className="grid grid-cols-1 gap-8 md:grid-cols-2">
              <FormField
                control={form.control}
                name="logo_set.primary_logo"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Primary Logo</FormLabel>
                    <FormControl>
                      <FileUploader
                        onUpload={(file) => field.onChange(file)}
                        value={field.value}
                      />
                    </FormControl>
                  </FormItem>
                )}
              />
              <FormField
                control={form.control}
                name="logo_set.secondary_logo"
                render={({ field }) => (
                  <FormItem>
                    <FormLabel>Secondary Logo</FormLabel>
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

            <FormField
              control={form.control}
              name="font_family"
              render={({ field, fieldState }) => (
                <FormItem>
                  <FormLabel>Font Family</FormLabel>
                  <FormControl>
                    <Input placeholder="Arial" {...field} />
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
              disabled={!form.formState.isValid || isCreating || isUpdating}
              type="submit"
            >
              {isCreating || isUpdating ? "Saving..." : "Save"}
            </Button>
          </div>
        </form>
      </Form>
    </div>
  );
}
