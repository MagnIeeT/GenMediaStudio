import { formatRelativeTime } from "@/lib/date";
import { describe, expect, test } from "vitest";

describe("formatRelativeTime", () => {
  test("should format time as seconds ago", () => {
    const date = new Date(new Date().getTime() - 5000);
    expect(formatRelativeTime(date)).toBe("5s ago");
  });

  test("should format time as minutes ago", () => {
    const date = new Date(new Date().getTime() - 2 * 60 * 1000);
    expect(formatRelativeTime(date)).toBe("2m ago");
  });

  test("should format time as hours ago", () => {
    const date = new Date(new Date().getTime() - 3 * 60 * 60 * 1000);
    expect(formatRelativeTime(date)).toBe("3h ago");
  });

  test("should format time as days ago", () => {
    const date = new Date(new Date().getTime() - 4 * 24 * 60 * 60 * 1000);
    expect(formatRelativeTime(date)).toBe("4d ago");
  });

  test("should handle 0 seconds", () => {
    const date = new Date();
    expect(formatRelativeTime(date)).toBe("0s ago");
  });
});
