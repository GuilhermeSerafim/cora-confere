import { test, expect } from "@playwright/test";

test("a equipe revisa, aprova e recomeça pelo teclado", async ({page}) => {
  await page.goto("/#conversa");
  const control = page.getByRole("button", {name: "Responder como equipe"});
  await control.focus();
  await expect(control).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("log").getByText("Paulo Souza comprou. Ana é a hóspede.")).toBeVisible();
  await expect(page.getByText("Posso lançar assim?", {exact:true})).toBeVisible();
  await page.keyboard.press("Space");
  await expect(page.getByText("Venda 1047", {exact: true})).toBeVisible();
  await expect(page.locator(".receipt p")).toHaveText("Lançamento no seu CRM. Paulo Souza consta como comprador e Ana Souza como hóspede.");
  await page.keyboard.press("Enter");
  await expect(control).toBeFocused();
  await expect(page.getByText("Venda 1047", {exact: true})).toHaveCount(0);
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

test("o compositor aceita anexo, contato e correção antes da aprovação", async ({page}) => {
  await page.emulateMedia({reducedMotion:"reduce"});
  await page.goto("/#conversa");
  const message = page.getByRole("textbox", {name:"Mensagem para a Cora"});
  await message.fill("@an");
  await message.press("Enter");
  await expect(message).toHaveValue("Ana Souza");
  await page.locator('input[type="file"]').setInputFiles({name:"reserva.txt", mimeType:"text/plain", buffer:Buffer.from("Hotel Aurora")});
  await page.getByRole("button", {name:"Exibição da atividade", exact:true}).click();
  await page.getByRole("button", {name:"Detalhada", exact:true}).click();
  await message.press("Enter");
  await expect(page.locator(".sent-file")).toHaveText("reserva.txt");
  const history = page.getByRole("button", {name:"2 etapas concluídas"});
  await expect(history).toHaveAttribute("aria-expanded","true");
  await page.locator(".activity-rail summary").filter({hasText:"Conferir comprador"}).click();
  await expect(page.getByText("Comprador: Ana Souza. Hóspede: Ana Souza. Total: R$ 840.")).toBeVisible();
  await expect(page.locator(".receipt")).toHaveCount(0);
  await page.getByRole("button", {name:"Editar comprador"}).click();
  await expect(message).toBeFocused();
  await message.fill("Maria Oliveira");
  await message.press("Enter");
  await page.getByRole("button", {name:"Aprovar lançamento fictício"}).click();
  await expect(page.locator(".receipt p")).toContainText("Maria Oliveira consta como comprador");
});

test("interromper o lançamento permite tentar novamente sem duplicar a venda", async ({page}) => {
  await page.goto("/#conversa");
  await page.getByRole("button", {name:"Responder como equipe"}).click();
  const approve = page.getByRole("button", {name:"Aprovar lançamento fictício"});
  await approve.click();
  await page.getByRole("button", {name:"Interromper resposta"}).click();
  await expect(approve).toBeVisible();
  await expect(page.getByText("Atividade interrompida", {exact:true})).toBeVisible();
  await expect(page.locator(".receipt")).toHaveCount(0);
  await approve.click();
  await expect(page.locator(".receipt")).toHaveCount(1);
  await page.getByRole("button", {name:"Rever conversa"}).click();
  await expect(page.getByText("Atividade interrompida", {exact:true})).toHaveCount(0);
});
