import { test, expect } from "@playwright/test";

test("marca e título abrem o filme", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(/Agente de IA\s*para agências de viagens/i);
  await expect(page.locator(".air-cold .air-sr")).toHaveText("Cora Confere");
});
test("o celular com movimento reduzido chega à conversa", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator(".air-still")).toHaveCount(2);
  await expect(page.getByRole("heading", {name: /Qual cliente você visitaria/})).toBeVisible();
  await page.locator("#conversa").scrollIntoViewIfNeeded();
  await expect(page.locator("#conversa h2")).toBeInViewport();
});
test("falha do vídeo conserva abertura e conversa", async ({ page }) => {
  await page.route("**/*.mp4", route => route.abort());
  await page.goto("/");
  await expect(page.locator(".air-still")).toHaveCount(2);
  await expect(page.getByRole("heading", {level: 1})).toBeVisible();
  await expect(page.locator("#conversa")).toBeAttached();
});
