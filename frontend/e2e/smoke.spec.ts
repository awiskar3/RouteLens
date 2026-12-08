import { expect, test } from "@playwright/test";

test("overview shell loads", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Routing overview" })).toBeVisible();
  await expect(page.getByText("RouteLens v0.1 · Demo mode")).toBeVisible();
});

test("prefix explorer is reachable", async ({ page }) => {
  await page.goto("/prefixes");
  await expect(page.getByRole("heading", { name: /Prefix explorer/i })).toBeVisible();
  await expect(page.getByRole("textbox", { name: "Prefix or IP" })).toHaveValue("103.1.0.0/16");
});
