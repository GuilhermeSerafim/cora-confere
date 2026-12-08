# Landing da Cora Confere — plano de implementação

> Para execução por agentes, usar `superpowers:executing-plans` na execução nativa ou `superpowers:subagent-driven-development` se Guiler escolher delegação. Marcar cada etapa concluída com `- [x]`.

**Objetivo.** Apresentar a Cora como agente de IA para agências de viagens, demonstrar uma delegação revisada pela equipe e abrir o WhatsApp do Guiler para solicitar uma demonstração.

**Arquitetura.** Criar um projeto web em `landing/`, independente do aplicativo Windows. A rota inicial e os links são renderizados estaticamente. O filme, a conversa fictícia e a galeria usam componentes React de cliente. A conversa mantém todo o estado na página.

**Stack.** Next.js App Router, React, TypeScript, Tailwind CSS, estrutura shadcn/ui e `lucide-react`. Playwright para testes de navegador.

**Spec.** [Desenho aprovado e critérios de revisão](../specs/2026-12-08-landing-cora-design.md).

## Restrições globais

- Escrever em português brasileiro para donos e equipes de agências de viagens. O PaxPro aparece no exemplo do piloto. Autonomia ampliada e outros CRMs pertencem à visão de evolução.
- A página começa dentro do avião, com marca pequena e título. A conversa vem imediatamente após o filme; a galeria vem depois da conversa nesta proposta de composição.
- A simulação usa dados fictícios. A aprovação altera somente o estado local. O único objetivo comercial é “Solicitar demonstração”.
- Usar os dois componentes de [docs/prompt/components](../../prompt/components). Extrair as implementações até o respectivo `export default`. Os trechos seguintes chamados `demo.tsx` mostram o uso. Na criação do plano, os prompts estavam presentes na árvore local e fora do Git; ao executar em outra worktree, levar os dois arquivos a partir da árvore original.
- Usar a Acai Travel como referência para o encadeamento da mensagem. A copy e os resultados apresentados devem corresponder à Cora.

## Foco da revisão

1. Conexão lenta ou falha de vídeo: a identificação da Cora deve continuar legível e a rolagem deve chegar à conversa.
2. Tela estreita e movimento reduzido: o título final funciona sem a nota de apoio, e as imagens estáticas conduzem à mesma demonstração.
3. Navegação por teclado: o visitante consegue responder, aprovar e rever o caso com foco visível e ordem previsível.
4. Pedido de demo feito antes da aprovação: número e mensagem já estão corretos e o botão continua acessível em todas as etapas.
5. Galeria em tela pequena: abrir e fechar uma janela preserva o acesso ao crédito e à conversa.

## Mapa de arquivos

Todos os caminhos abaixo são relativos a `landing/`. Comandos npm são executados nessa pasta, exceto o comando de criação.

| Arquivos | Responsabilidade |
| --- | --- |
| `package.json`, `package-lock.json`, `next.config.ts`, `tsconfig.json`, `postcss.config.mjs`, `components.json` | Projeto, exportação estática, estilos e alias `@/` na raiz de `landing/` |
| `app/layout.tsx`, `app/page.tsx`, `app/globals.css` | Idioma, metadados, ordem das seções e estilos da página |
| `components/ui/cabin-to-sky-film-hero.tsx`, `public/filme/` | Rolagem, versões do filme e quadros estáticos |
| `components/conversa-cora.tsx` | Conversa local, aprovação e reinício |
| `components/ui/airplane-window-gallery.tsx`, `components/galeria-cora.tsx`, `public/janelas/` | Galeria do 21st e conteúdo do caso fictício |
| `playwright.config.ts`, `tests/hero.spec.ts`, `tests/conversa.spec.ts`, `tests/galeria.spec.ts` | Verificações dos três incrementos |

### 1. Entregar a abertura com o filme original

**Interface.** A página importa `CabinToSkyFilmHero()` de `@/components/ui/cabin-to-sky-film-hero`. A seção seguinte usa `id="conversa"`.

- [ ] Na raiz do repositório, criar a base com `npx create-next-app@latest landing --ts --tailwind --eslint --app --no-src-dir --use-npm --import-alias "@/*" --disable-git --yes`. Configurar shadcn/ui para Next.js, instalar `lucide-react` e `@playwright/test` e registrar o lockfile. Configurar `output: "export"`, idioma `pt-BR`, título “Cora Confere | Agente de IA para agências de viagens” e servidor local para o Playwright.
- [ ] Em `hero.spec.ts`, criar os testes “primeira cena”, “movimento reduzido no celular” e “filme indisponível”. A primeira cena deve conter a marca e um único H1. Com viewport 375 × 812 e `reducedMotion: "reduce"`, verificar a presença dos quadros de cabine e céu, o título final e a chegada a `#conversa`. No terceiro teste, abortar `**/*.mp4` antes de navegar e conferir o título inicial e o acesso à seção seguinte. Rodar `npx playwright test tests/hero.spec.ts` na base inicial e observar a falha nas asserções do hero.
- [ ] Adaptar o componente baixado com a diretiva `"use client"`. Preservar a sincronização original, o recorte de celular e a opção de som. Usar os arquivos de mídia referenciados no prompt, com pôster imediato. Em erro de vídeo, reutilizar o modo de quadros estáticos. Garantir texto inicial legível enquanto o vídeo carrega.
- [ ] Aplicar a marca “Cora Confere”. Redação inicial proposta para o H1: “Agente de IA para agências de viagens”. No avanço pela janela, “A bordo”; no exterior, “E se sobrasse tempo?”; no plano aberto, “Qual cliente você visitaria?”. Nota de desktop: “Veja uma tarefa nas mãos da Cora.” Incluir a mesma abertura e encerramento na variante estática. Renderizar após o filme a seção “Uma tarefa nas mãos da Cora”.
- [ ] Rodar novamente o teste do hero e fazer uma passagem manual por rolagem a 1440 × 900 e 375 × 812. Conferir a posição das palavras sobre a cabine e o céu e a transição até a seção seguinte. Registrar o incremento em um commit local.

### 2. Entregar a conversa e o pedido de demonstração

**Interface.** `ConversaCora()` contém apenas a simulação. `app/page.tsx` monta o componente dentro de `#conversa`, ao lado de um link HTML “Solicitar demonstração”, independente do estado do chat.

- [ ] Em `tests/conversa.spec.ts`, escrever um teste que percorra o fluxo com Tab, Enter e Espaço, confira o resumo antes da aprovação e volte ao início. Outro teste examina o link no início, na revisão e no resultado. Verificar o destino sem enviar mensagens:
  
  ```ts
  const href = await page.getByRole("link", { name: "Solicitar demonstração" }).getAttribute("href");
  const destino = new URL(href!);
  expect(destino.origin + destino.pathname).toBe("https://wa.me/5511970349947");
  expect(destino.searchParams.get("text")).toBe("Oi, Guiler! Gostaria de agendar uma demonstração da Cora para minha agência de viagens.");
  ```

- [ ] Rodar `npx playwright test tests/conversa.spec.ts`. Confirmar que os controles e o link esperados ainda estão ausentes.
- [ ] Implementar três estados de apresentação: pedido inicial, revisão e resultado. Começar com “Demonstração com dados fictícios”, o pedido para Ana Souza no Hotel Aurora, de 10 a 13 de janeiro, total de R$ 840, e a pergunta sobre o comprador. “Responder como equipe” revela “Paulo Souza comprou. Ana é a hóspede.” e o resumo com “Posso lançar assim?”. “Aprovar lançamento fictício” revela a venda ilustrativa 1047, Paulo como comprador e Ana como hóspede. “Rever conversa” restaura o início. Usar botões nativos, foco visível e anúncio acessível da nova resposta.
- [ ] Montar o link de WhatsApp com a mensagem codificada e acrescentar o crédito “Desenvolvido por Guiler” apontando para `https://guiler.vercel.app/` no rodapé. Testar ambos os destinos; para o WhatsApp, conferir a URL e a mensagem decodificada.
- [ ] Rodar os testes do hero e da conversa. Verificar que voltar ao início remove o resultado anterior e que aprovar a simulação não envia requisição de gravação. Fazer um commit local deste fluxo.

### 3. Integrar a galeria e verificar a página completa

**Interface.** `GaleriaCora()` fornece três `WindowItem` a `AirplaneWindowGallery`. A página monta a galeria entre `#conversa` e o rodapé. O CTA permanece na seção anterior.

- [ ] Em `tests/galeria.spec.ts`, escrever “galeria depois da conversa” e “janela abre e fecha pelo teclado”. Verificar a ordem das seções, abrir uma janela com Enter, fechar com Escape e alcançar o link do rodapé. Rodar `npx playwright test tests/galeria.spec.ts` e confirmar a falha pela ausência da galeria.
- [ ] Extrair o componente do segundo prompt. Como composição inicial, usar três imagens locais preparadas a partir do próprio caso fictício: pedido, revisão do comprador e venda conferida. Nomear as janelas com essas etapas, fornecer texto alternativo e traduzir os controles. Manter a troca automática desligada. Em movimento reduzido, permitir selecionar as janelas com transições suprimidas. Depois de fechar, devolver o foco à janela selecionada.
- [ ] Rodar `npx playwright test`, `npx eslint .` e `npm run build`. Esperar testes aprovados, lint sem erros e `out/index.html` gerado. Servir `out/` localmente com `npx serve out` e validar a versão exportada no desktop e no celular: mídia carregada, ausência de rolagem horizontal, conversa alcançável, links de WhatsApp e portfólio corretos. Verificar foco, legibilidade e enquadramento antes de encerrar a revisão.
- [ ] Registrar a integração final em um commit local. Entregar a prévia local, os resultados dos testes e qualquer ajuste editorial feito ao acomodar as frases na tela. A publicação é uma etapa posterior.

