# Como transformar um fluxo do PaxPro em playbook

Primeiro desenhamos o que acontece com a venda. Depois conferimos esse desenho com as fontes e revisamos as decisões antes de aprovar o fluxo. **Só o fluxo confirmado vira playbook.** Usamos a `playbook-creator` nessa última etapa, para que outra pessoa consiga repetir a operação e reconhecer o resultado.

```mermaid
flowchart TD
    A["Escolher uma operação e o resultado esperado"] --> B["Desenhar os passos e as decisões"]
    B --> C["Conferir cada caminho e registrar a evidência"]
    C --> D{"O fluxo confere?"}
    D -->|Há dúvida ou divergência| E["Registrar o ponto, investigar e corrigir o desenho"]
    E --> B
    D -->|Sim, revisão registrada| F["Usar a playbook-creator no formato SOP"]
    F --> G["Conferir o texto com o fluxo e publicar o Markdown"]
```

## 1. Desenhar a rotina

Abrir um rascunho em `docs/playbooks/fluxos/<nome-da-operacao>.md`, com o estado **Em revisão**. Dar um nome que diga o que acontece no sistema. **Preparar o formulário**, **salvar a venda** e **cancelar a venda** têm resultados diferentes.

O rascunho reúne cinco informações.

- **Início e fim.** O que disparou a rotina, em que estado a venda começa e o que alguém verá na tela quando terminar.
- **Entradas.** Quais dados são necessários, de onde vêm e como identificar a venda, o produto e os viajantes corretos.
- **Fluxo.** Um diagrama Mermaid com o caminho principal e suas decisões. Anotar quem age em cada etapa, o nome do controle no PaxPro e o resultado esperado.
- **Exceções e efeitos.** O que muda se faltar um dado, houver mais de um registro possível ou existir um título financeiro. Identificar as ações que gravam dados e o que permanece no histórico.
- **Fontes e dúvidas.** Vincular o guia, a transcrição com o minuto do vídeo ou a observação de tela que sustenta cada decisão. Se um trecho estiver ambíguo, escrever a pergunta no ponto correspondente.

## 2. Confirmar o fluxo

Comparar cada passo do desenho com a fonte disponível. A tabela abaixo mostra como registrar a revisão no próprio rascunho.

| Passo ou decisão | O que deve acontecer | Evidência e data | O que falta confirmar |
| --- | --- | --- | --- |
| Salvar uma nova hospedagem | A busca localiza a venda gravada e ela reabre com os dados conferidos | Em 07/12/2026, a busca pelo localizador encontrou a venda fictícia 127 e a ficha reabriu com os 12 campos conferidos. | Revisar o resultado e a regra para identificar o responsável pela compra. |

Indicar se a evidência vem **do treinamento**, **da tela atual**, **de um teste concluído** ou **do relato de Gil**. A aula pode explicar o caminho. Para registrar que o teste passou, precisamos ter observado o resultado final. Quando a dúvida for sobre o trabalho da agência, como quem lança os valores usados por Denise, levar a pergunta à Gil no momento combinado.

Submeter o desenho à revisão antes de publicar. Registrar a data e quais caminhos receberam aprovação. Se houver uma dúvida que mude a ação ou o resultado, manter aquele caminho **Em revisão** e voltar ao desenho. Conferir o fluxo é uma decisão sobre a documentação. Executar ações em uma venda real depende da autorização para aquela operação.

## 3. Aplicar a playbook-creator e publicar

Usar o formato **SOP** da skill, o procedimento passo a passo para uma tarefa recorrente. Manter uma fonte Markdown por operação. Para leitura, gerar o Word a partir dela. Para execução assistida, manter o arquivo `.sop.md` e validá-lo com o script da skill. A entrada é o fluxo conferido, com as fontes e o registro do teste. [Instruções da playbook-creator](https://github.com/DataSift-Ty-Personal/SiftStack/blob/main/skills/playbook-creator/SKILL.md) · [Modelo de SOP](https://github.com/DataSift-Ty-Personal/SiftStack/blob/main/skills/playbook-creator/references/sop-template.md)

Use este pedido com o rascunho confirmado.

> Use a playbook-creator, no formato SOP, para transformar este fluxo confirmado em um playbook Markdown do PaxPro. Preserve a ordem, os responsáveis, os rótulos da interface e as decisões aprovadas. Inclua as entradas e suas origens, o fluxograma, os passos, as exceções, os efeitos da operação, um exemplo com dados fictícios e o critério observável de conclusão. Mantenha as referências e a data da confirmação. Se encontrar uma lacuna que mude o procedimento, indique o ponto para nova revisão.

Antes de publicar, percorrer o exemplo usando o texto e o diagrama. Conferir se ambos levam ao mesmo resultado em cada caminho aprovado. Publicar em `docs/playbooks/<nome-da-operacao>.md` e colocar o link no índice desta página. Aproveitar o rascunho para a versão final e preservar nele as evidências da confirmação. Se o PaxPro mudar uma etapa, reabrir a revisão daquele trecho e registrar o que foi reconfirmado.

## Índice das rotinas

| Rotina | O que já sabemos | O que precisa de confirmação |
| --- | --- | --- |
| Criar uma venda de hospedagem · [Word](criar-venda-hospedagem.docx) · [Markdown](criar-venda-hospedagem.md) · [SOP para agentes](criar-venda-hospedagem.sop.md) | A venda 127 confirmou o fluxo sem valor. Quatro agentes criaram as vendas 128 a 131 com tarifa e conferiram os 12 campos na reabertura. [Resultados dos testes](fluxos/criar-venda-hospedagem.md) | Incorporar ao SOP a entrada da tarifa, a conferência do comprador e as respostas observadas após salvar. Definir o que fazer quando a confirmação omite o comprador. Implementar e testar a leitura da confirmação e o aviso de dados faltantes. |
| Cancelar uma venda de teste | A aula orienta conferir e tratar os títulos financeiros (00:17–00:45), remover viajantes e cancelar todos os produtos (00:58–01:25). Após salvar, o cartão permanece no histórico, cinza, com o status **Cancelada** (01:26–01:32). [Transcrição da aula](../context/cancelamento-de-vendas.txt) | Desenhar os caminhos com e sem títulos e conferir o resultado. O botão **Remover Viajante** apareceu na venda 127 reaberta com um viajante. O teste de criação terminou antes de acionar esse controle. [Observação no rascunho](../paxpro/vendas/nova-venda.md#viajante-contato-e-valores) |

Se a conta da Gil precisa permanecer sem registros fictícios, o teste completo de **criar, salvar, reabrir e cancelar** deve ocorrer em uma conta de testes. Na conta da agência, podemos demonstrar o preenchimento até a revisão e sair do rascunho antes de salvar.
