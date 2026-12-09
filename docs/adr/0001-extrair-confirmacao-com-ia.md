# ADR 0001 — Extrair os campos da confirmação com IA

**Estado:** aceito em 04/12/2026 para a demonstração. A extração foi implementada e exercitada no aplicativo instalado com uma confirmação fictícia. A avaliação por Gil e a extração de e-mails reais de clientes seguem pendentes.

**Aplicação na demo de 08/12/2026.** A escolha de usar IA para extrair dados da confirmação se aplica a **DEMO-01**. H01–H03 abaixo preservam o cenário apresentado na reunião, em que já havia um número de venda. Na demo atual, a busca inicial usa o localizador da reserva. O PaxPro atribui o número à nova venda ao gravá-la. No teste instalado, a IA extraiu a confirmação de Teste Verbena e a pessoa que operava o aplicativo aprovou os dados antes da gravação. [DEMO-01 · Criação](../specs/criar-venda-hospedagem/spec.md) · [Aceite da demonstração no Windows](../specs/demonstracao-windows/aceite.md)

## Contexto

Gil quer aproveitar os dados de uma confirmação de hospedagem para preencher uma venda existente. A proposta discutida na reunião prevê a leitura do texto, o preenchimento dos campos e a revisão por Gil. O formato usado pelo fornecedor ainda precisa ser observado. [Reunião, 13:57–15:17 e 17:11–17:30](../context/perguntas-e-resultados.md#o-que-já-sabemos)

## Alternativas consideradas

Regras fixas de extração funcionam bem quando o fornecedor mantém um modelo estável de e-mail. São fáceis de testar e dispensam o custo por chamada ao modelo. A razão para experimentar IA em H01 é que o mesmo dado pode vir com outra redação. Por exemplo, “check-out em 13/01” e “saída na manhã de 13 de janeiro” podem indicar a mesma data. São exemplos fictícios. A variedade dos e-mails que Gil recebe e a precisão da extração ainda precisam ser verificadas.

Um agente de IA também poderia escolher os cliques ao ler a tela. Isso facilitaria explorar telas novas, mas tornaria menos previsível qual registro ou campo seria alterado. No PaxPro, **Fornecedor** e **Hotel (Fornecedor de Serviço)** são campos distintos. Um procedimento com o destino de cada valor definido em código permite conferir se o hotel foi preenchido no lugar certo. [Campos observados na hospedagem](../paxpro/vendas/hospedagem.md#campos-e-comportamento-observado)

## Decisão

A demonstração usará IA para ler a confirmação. O modelo recebe o texto necessário e devolve os campos previstos em H01, sinalizando ausências. A automação usa o número da venda informado por Gil para localizar o registro em H02. Gil revisa os valores e decide o que salvar em H03. A escolha do modelo específico permanece aberta. [Proposta inicial e requisitos H01–H03](../context/proposta-inicial-paxpro.md#fluxo-proposto-para-uma-venda-existente)

## Consequências

A implementação proposta para a demo usa um **playbook em Markdown** para documentar cada operação confirmada, suas exceções e o resultado esperado. A automação em código segue esses passos e relê os campos após preenchê-los. Assim podemos testar a navegação com dados conhecidos e avaliar a leitura dos e-mails separadamente. Uma mudança na regra da agência exige revisar o playbook, ajustar o código afetado e testar o novo comportamento. [Como confirmar e publicar um playbook](../playbooks/README.md)

Para avaliar a escolha, comparar a extração de hotel, datas e reserva com exemplos conferidos por Gil. Incluir um caso com data de saída ausente e verificar se a ferramenta sinaliza a lacuna e preserva o valor já cadastrado, conforme H03. Registrar as correções necessárias e o custo por confirmação. Se um formato estável puder ser lido por regras locais com a mesma qualidade e menor custo, vale reavaliar o uso de IA para esse formato. O envio de texto à API também exige definir quais dados do e-mail são necessários.
