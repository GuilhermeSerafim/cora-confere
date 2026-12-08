import { test, expect } from "@playwright/test";

test("a equipe revisa, aprova e recomeça pelo teclado", async ({page}) => {
  await page.goto("/#conversa");
  const control = page.getByRole("button", {name: "Responder como equipe"});
  await control.focus();
  await page.keyboard.press("Enter");
  await expect(page.getByText("Paulo Souza comprou. Ana é a hóspede.")).toBeVisible();
  await expect(page.getByText("Posso lançar assim?", {exact:true})).toBeVisible();
  await page.keyboard.press("Space");
  await expect(page.getByText(/Venda fictícia 1047/)).toBeVisible();
  await page.keyboard.press("Enter");
  await expect(control).toBeFocused();
  await expect(page.getByText(/Venda fictícia 1047/)).toHaveCount(0);
});
test("WhatsApp disponível em cada etapa e crédito do desenvolvedor", async ({page}) => {
  await page.goto("/#conversa");
  for (const label of ["Responder como equipe","Aprovar lançamento fictício","Rever conversa"]) {
    const url = new URL((await page.getByRole("link",{name:"Solicitar demonstração"}).getAttribute("href"))!);
    expect(url.origin+url.pathname).toBe("https://wa.me/5511970349947");
    expect(url.searchParams.get("text")).toBe("Oi, Guiler! Gostaria de agendar uma demonstração da Cora para minha agência de viagens.");
    await page.getByRole("button",{name:label}).click();
  }
  await expect(page.getByRole("link",{name:"Desenvolvido por Guiler"})).toHaveAttribute("href","https://guiler.vercel.app/");
});
