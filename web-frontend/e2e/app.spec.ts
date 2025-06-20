import { test, expect } from "@playwright/test";

test("should navigate to the auth page if not logged in", async ({ page }) => {
  await page.goto("/");
  await page.click("text=Enter Demo");
  await expect(page).toHaveURL((url) => url.pathname === "/auth");
});

test("should redirect to the auth page if not logged in", async ({ page }) => {
  await page.goto("/home");
  await expect(page).toHaveURL((url) => url.pathname === "/auth");
});
