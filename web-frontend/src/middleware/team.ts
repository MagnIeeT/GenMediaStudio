import type { TeamState } from "@/types/team";
import { NextRequest, NextResponse } from "next/server";

const excludedPaths = ["/teams", "/settings"];

export function teamMiddleware(req: NextRequest) {
  if (excludedPaths.some((path) => req.nextUrl.pathname.startsWith(path))) {
    return;
  }

  const teamState = req.cookies.get("team_state")?.value;
  if (teamState) {
    const activeTeamId = (JSON.parse(teamState) as TeamState).id;
    if (activeTeamId) return;
  }
  return NextResponse.redirect(new URL("/teams", req.url));
}
