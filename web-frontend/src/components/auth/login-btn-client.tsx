"use client";

import GoogleLogo from "@/components/assets/google-logo";
import { Button } from "@/components/ui/button";
import { signIn, type SignInOptions } from "next-auth/react";
import { useSearchParams } from "next/navigation";

export default function LoginBtnClient() {
  const params = useSearchParams();
  const callbackUrl = params.get("callbackUrl");
  const signInOptions: SignInOptions | undefined = callbackUrl
    ? { callbackUrl }
    : undefined;

  return (
    <Button
      variant="outline"
      className="w-full bg-zinc-50 hover:bg-zinc-100 dark:bg-zinc-900 dark:hover:bg-zinc-800"
      onClick={() => signIn("google", signInOptions)}
    >
      <GoogleLogo className="mr-2 h-4 w-4" />
      Login with Google
    </Button>
  );
}
