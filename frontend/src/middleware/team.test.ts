import { NextRequest, NextResponse } from "next/server";
import { describe, expect, test } from "vitest";
import { teamMiddleware } from "./team";

describe("teamMiddleware", () => {
  test("should do nothing if the path is excluded", () => {
    const req = new NextRequest(new URL("http://localhost/teams"));
    const result = teamMiddleware(req);
    expect(result).toBeUndefined();
  });

  test("should do nothing if the active team is set", () => {
    const req = new NextRequest(new URL("http://localhost/"));
    req.cookies.set("team_state", JSON.stringify({ id: "team-123" }));
    const result = teamMiddleware(req);
    expect(result).toBeUndefined();
  });

  test("should redirect to /teams if the active team is not set", () => {
    const req = new NextRequest(new URL("http://localhost/"));
    const result = teamMiddleware(req);
    expect(result).toBeInstanceOf(NextResponse);
    expect(result?.headers.get("location")).toBe("http://localhost/teams");
  });
});
