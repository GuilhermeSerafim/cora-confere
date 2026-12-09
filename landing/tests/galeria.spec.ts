import { test, expect } from "@playwright/test";

test("galeria após a conversa permite abrir e voltar ao assento",async({page})=>{
  await page.setViewportSize({width:375,height:812});
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/");
  await expect(page.locator("#conversa ~ #galeria")).toBeAttached();
  const janela=page.locator("[data-window]").first();
  await page.locator("#galeria").scrollIntoViewIfNeeded();
  await expect(page.locator("[data-window]")).toHaveCount(2);
  const vista = page.locator("[data-window]").nth(1).locator("img");
  await expect.poll(() => vista.evaluate((img) => (img as HTMLImageElement).naturalWidth)).toBeGreaterThanOrEqual(1440);
  await expect(vista).toHaveCSS("opacity", "1");
  await expect(janela).not.toHaveAttribute("data-closed","true");
  await janela.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(janela).toBeFocused();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
});

test("duas janelas trocam de destino e o passeio amplia a foto e retorna", async ({ page }) => {
  await page.goto("/");
  const gallery = page.locator("#galeria");
  await gallery.scrollIntoViewIfNeeded();
  await expect(gallery.locator("[data-place]").first()).toContainText("Atol de Malé do Sul");
  await expect(gallery.locator("[data-place]").nth(1)).toContainText("Monte Fuji");
  await expect(gallery.locator("[data-place]").first()).toContainText("Grand Canyon", { timeout: 6500 });
  await expect(gallery.getByRole("dialog")).toBeVisible();
  await expect.poll(() => gallery.locator("[data-vista]").evaluate((img) => (img as HTMLImageElement).naturalWidth)).toBeGreaterThanOrEqual(1440);
  await expect(gallery.getByRole("dialog")).toHaveCount(0, { timeout: 5500 });
  await gallery.getByRole("button", { name: "Pausar movimento" }).click();
  await expect(gallery.getByRole("button", { name: "Retomar movimento" })).toHaveAttribute("aria-pressed", "true");
  await gallery.getByRole("button", { name: "Rever passeio" }).click();
  await expect(gallery.locator("[data-place]").first()).toContainText("Atol de Malé do Sul");
});
