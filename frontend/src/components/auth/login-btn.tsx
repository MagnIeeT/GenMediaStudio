import GoogleLogo from "@/components/assets/google-logo";
import LoginBtnClient from "@/components/auth/login-btn-client";
import { Button } from "@/components/ui/button";
import { Suspense } from "react";

function Fallback() {
  return (
    <Button variant="outline" className="w-full bg-zinc-100 dark:bg-zinc-900" disabled>
      <GoogleLogo className="mr-2 h-4 w-4" />
      Login with Google
    </Button>
  );
}

export default function LoginBtn() {
  return (
    <Suspense fallback={<Fallback />}>
      <LoginBtnClient />
    </Suspense>
  );
}
