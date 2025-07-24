"use server";

import { cookies } from "next/headers";

export async function getSidebarState() {
  const sidebarState = (await cookies()).get("sidebar_state");
  const isSidebarOpen = sidebarState?.value !== "false";
  return { isSidebarOpen };
}
