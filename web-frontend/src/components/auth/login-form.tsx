import LoginBtn from "@/components/auth/login-btn";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";

export default function LoginForm() {
  return (
    <Card className="mx-auto max-w-sm w-full">
      <CardHeader>
        <CardTitle className="text-center text-2xl">Welcome!</CardTitle>
        <CardDescription className="text-center">
          Please login with your Google account to continue.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <LoginBtn />
      </CardContent>
    </Card>
  );
}
