import { auth, authConfig } from "@/lib/auth";
import { NextResponse, type MiddlewareConfig } from "next/server";
import { teamMiddleware } from "./middleware/team";

export default auth((req) => {
  if (!req.auth) {
    const loginUrl = new URL(authConfig.pages?.signIn ?? "/auth", req.url);
    loginUrl.searchParams.set("callbackUrl", req.nextUrl.pathname);
    return NextResponse.redirect(loginUrl);
  }
  return teamMiddleware(req);
});

export const config: MiddlewareConfig = {
  matcher: [
    "/((?!_next/static|_next/image|favicon.ico|auth|auth/error|api/auth|api/trpc|$).*)",
  ],
};
