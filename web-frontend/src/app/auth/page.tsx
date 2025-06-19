import LoginForm from "@/components/auth/login-form";

export default function Page() {
  return (
    <div className="flex h-screen w-screen items-center justify-center bg-zinc-50 dark:bg-[rgb(14,14,16)]">
      <LoginForm />
    </div>
  );
}
