import { expect, test } from "@playwright/test";

for (const route of ["/", "/boats.html", "/events.html", "/pricing.html", "/gallery.html", "/join.html"])
  test(`${route} opens`, async ({ page }) => {
    await page.goto(route);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  });
