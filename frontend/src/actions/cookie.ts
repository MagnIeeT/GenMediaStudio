"use server";

import { cookies } from "next/headers";

export async function getSidebarState(id?: string) {
  const cookieName = id ? `sidebar_state_${id}` : "sidebar_state";
  const sidebarState = (await cookies()).get(cookieName);
  const isSidebarOpen = sidebarState?.value !== "false";
  return { isSidebarOpen };
}

export async function getActiveTeamId() {
  const teamStateCookie = (await cookies()).get("team_state")?.value;
  const activeTeamId = teamStateCookie ? JSON.parse(teamStateCookie).id : null;
  if (!activeTeamId) {
    throw new Error("No active team found");
  }
  return activeTeamId;
}

export async function setTeamState(teamId: string, name: string) {
  (await cookies()).set("team_state", JSON.stringify({ id: teamId, name }));
}
