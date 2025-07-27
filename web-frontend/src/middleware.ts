import { auth } from "@/lib/auth";
import { teamMiddleware } from "@/middleware/team";

export default auth(teamMiddleware);

export const config = {
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|auth|auth/error|api/auth|api/trpc|$).*)",
  ],
};
