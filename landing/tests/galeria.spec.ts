import { test, expect } from "@playwright/test";

test("galeria após a conversa permite abrir e voltar ao assento",async({page})=>{
  await page.setViewportSize({width:375,height:812});
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/");
  await expect(page.locator("#conversa ~ #galeria")).toBeAttached();
  const janela=page.locator("[data-window]").first();
  await expect(janela).not.toHaveAttribute("data-closed","true");
  await janela.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("dialog")).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toHaveCount(0);
  await expect(janela).toBeFocused();
  expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBe(true);
});
