import { test, expect } from "@playwright/test";

test("marca e título abrem o filme", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(/Agente de IA\s*para agências de viagens/i);
  const assinatura = page.locator(".air-cold").getByRole("img", { name: "Cora Confere" });
  await expect(assinatura.locator("use")).toHaveAttribute("href", "/marca/cora-confere.svg#nome");
  await expect.poll(() => assinatura.evaluate(svg => (svg as SVGSVGElement).getBBox().width)).toBeGreaterThan(200);
  await expect(page.locator(".chat-head img")).toHaveAttribute("src", "/marca/camafeu-alado.svg");
  await expect(page.locator("footer").getByRole("img", {name: "Cora Confere"})).toBeVisible();
});
test("o celular com movimento reduzido chega à conversa", async ({ page }) => {
  await page.setViewportSize({ width: 375, height: 812 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator(".air-still")).toHaveCount(2);
  await expect(page.locator(".air-still").getByRole("img", {name: "Cora Confere"})).toHaveCount(2);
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
