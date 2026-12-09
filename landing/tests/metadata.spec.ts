import { expect, test } from "@playwright/test";

test.use({ javaScriptEnabled: false });

test("entrega os ícones da marca e o cartão social no HTML inicial", async ({ page, request }) => {
  await page.goto("/");
  await expect(page.locator('head link[rel="icon"][type="image/png"]')).toHaveAttribute("sizes", "48x48");
  await expect(page.locator('head link[rel="apple-touch-icon"]')).toHaveAttribute("sizes", "180x180");
  const ico = await request.get("/favicon.ico");
  expect(ico.ok()).toBe(true);
  expect((await ico.body()).subarray(0, 4)).toEqual(Buffer.from([0, 0, 1, 0]));

  const meta = (property: string) => page.locator(`head meta[property="${property}"]`);
  const title = await page.title();
  await expect(meta("og:title")).toHaveAttribute("content", title);
  await expect(meta("og:locale")).toHaveAttribute("content", "pt_BR");
  await expect(meta("og:image:width")).toHaveAttribute("content", "1200");
  await expect(meta("og:image:height")).toHaveAttribute("content", "630");
  await expect(page.locator('head meta[name="twitter:card"]')).toHaveAttribute("content", "summary_large_image");
  const image = new URL((await meta("og:image").getAttribute("content"))!);
  const site = new URL((await meta("og:url").getAttribute("content"))!);
  expect(image.origin).toBe(site.origin);
  await expect(page.locator('head meta[name="twitter:image"]')).toHaveAttribute("content", image.href);
  const imageResponse = await request.get(image.pathname);
  expect(imageResponse.ok()).toBe(true);
  expect(imageResponse.headers()["content-type"]).toContain("image/jpeg");
});
