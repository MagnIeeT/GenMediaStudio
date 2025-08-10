"use client";

import { zodResolver } from "@hookform/resolvers/zod";
import { useRouter } from "next/navigation";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";

import { setTeamState } from "@/actions/cookie";
import { Button } from "@/components/ui/button";
import { FileUploader } from "@/components/ui/file-uploader";
import {
  Form,
  FormControl,
  FormDescription,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { trpc } from "@/trpc/client";

const formSchema = z.object({
  name: z.string().min(3),
  logo: z.string().nullable(),
});
type FormSchema = z.infer<typeof formSchema>;

export function NewTeamForm() {
  const router = useRouter();
  const form = useForm<FormSchema>({
    resolver: zodResolver(formSchema),
    defaultValues: {
      name: "",
      logo: null,
    },
  });

  const createTeam = trpc.team.create.useMutation({
    onSuccess: async (data) => {
      await setTeamState(data.teamId, form.getValues("name"));
      router.push("/home");
    },
  });

  function onSubmit(data: FormSchema) {
    createTeam.mutate(data);
  }

  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(onSubmit)} className="w-2/3 space-y-6">
        <FormField
          control={form.control}
          name="name"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Team name</FormLabel>
              <FormControl>
                <Input placeholder="Cymbal Inc." {...field} />
              </FormControl>
              <FormDescription>
                This is your new team&apos;s name.
              </FormDescription>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="logo"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Logo</FormLabel>
              <FormControl>
                <FileUploader
                  onUpload={(file) => field.onChange(file)}
                  value={field.value ?? ""}
                />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <Button
          type="submit"
          disabled={createTeam.isPending || !form.formState.isValid}
        >
          {createTeam.isPending ? "Creating team..." : "Create team"}
        </Button>
      </form>
    </Form>
  );
}
