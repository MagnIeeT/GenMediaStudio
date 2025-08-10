"use client";

import { Button } from "@/components/ui/button";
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
import { zodResolver } from "@hookform/resolvers/zod";
import { useForm } from "react-hook-form";
import { z } from "zod/v4";

const addUserSchema = z.object({
  email: z.email(),
});

type AddUserSchema = z.infer<typeof addUserSchema>;

export function AddUserForm({ teamId }: { teamId: string }) {
  const form = useForm<AddUserSchema>({
    resolver: zodResolver(addUserSchema),
    defaultValues: {
      email: "",
    },
  });
  const addUserMutation = trpc.team.addUser.useMutation();

  const onSubmit = form.handleSubmit(async (data) => {
    await addUserMutation.mutateAsync({ teamId, email: data.email });
  });

  return (
    <Form {...form}>
      <form onSubmit={onSubmit} className="space-y-8">
        <FormField
          control={form.control}
          name="email"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Email</FormLabel>
              <FormControl>
                <Input placeholder="name@example.com" {...field} />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <Button disabled={!form.formState.isValid} type="submit">
          Add User
        </Button>
      </form>
    </Form>
  );
}
