import { describe, expect, test, vi } from "vitest";
import { getActiveTeamId, getSidebarState, setTeamState } from "./cookie";

const mockCookies = {
  get: vi.fn(),
  set: vi.fn(),
};

vi.mock("next/headers", () => ({
  cookies: () => mockCookies,
}));

describe("cookie actions", () => {
  describe("getSidebarState", () => {
    test("should return isSidebarOpen as true when cookie is not set", async () => {
      mockCookies.get.mockReturnValue(undefined);
      const { isSidebarOpen } = await getSidebarState();
      expect(isSidebarOpen).toBe(true);
    });

    test('should return isSidebarOpen as false when cookie is set to "false"', async () => {
      mockCookies.get.mockReturnValue({ value: "false" });
      const { isSidebarOpen } = await getSidebarState();
      expect(isSidebarOpen).toBe(false);
    });

    test('should return isSidebarOpen as true when cookie is set to something other than "false"', async () => {
      mockCookies.get.mockReturnValue({ value: "true" });
      const { isSidebarOpen } = await getSidebarState();
      expect(isSidebarOpen).toBe(true);
    });
  });

  describe("getActiveTeamId", () => {
    test("should return the active team ID when the cookie is set", async () => {
      const teamState = { id: "team-123", name: "Test Team" };
      mockCookies.get.mockReturnValue({ value: JSON.stringify(teamState) });
      const activeTeamId = await getActiveTeamId();
      expect(activeTeamId).toBe("team-123");
    });

    test("should throw an error when the cookie is not set", async () => {
      mockCookies.get.mockReturnValue(undefined);
      await expect(getActiveTeamId()).rejects.toThrow("No active team found");
    });
  });

  describe("setTeamState", () => {
    test("should set the team_state cookie with the correct value", async () => {
      const teamId = "team-456";
      const name = "Another Team";
      await setTeamState(teamId, name);
      expect(mockCookies.set).toHaveBeenCalledWith(
        "team_state",
        JSON.stringify({ id: teamId, name })
      );
    });
  });
});
