import { test, expect } from "@playwright/test";

// Publicly accessible pages

test("should be able to access homepage without login", async ({ page }) => {
  await page.goto("/")
  await expect(page).toHaveURL((url) => url.pathname === "/");
});

test("should be able to access auth page without login", async ({ page }) => {
  await page.goto("/auth")
  await expect(page).toHaveURL((url) => url.pathname === "/auth");
});

test("should be able to access auth error page without login", async ({ page }) => {
  await page.goto("/auth/error?error=AccessDenied")
  await expect(page).toHaveURL((url) => url.pathname === "/auth/error");
});

// Authenticated pages

test("should navigate to the auth page if not logged in", async ({ page }) => {
  await page.goto("/");
  await page.click("text=Enter Demo");
  await expect(page).toHaveURL((url) => url.pathname === "/auth");
});

test("should redirect to the auth page if not logged in", async ({ page }) => {
  await page.goto("/home");
  await expect(page).toHaveURL((url) => url.pathname === "/auth");
});
