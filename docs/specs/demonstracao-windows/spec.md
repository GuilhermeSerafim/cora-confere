# Aplicativo de demonstração no Windows

**Design para revisão · 08/12/2026.** Quem apresenta instala o aplicativo no próprio PC Windows, cola o texto fictício de uma confirmação de hotel e conduz a operação em português. O que Gil deve poder avaliar é se consegue conferir os dados que vieram do e-mail, corrigir um erro e reconhecer a venda que ficou gravada no PaxPro. Uma segunda operação permite cancelar o registro de teste.

## O que aparece na conversa

A tela tem a conversa e um campo para escrever. A pergunta sobre o próximo passo aparece logo abaixo do resumo. A pessoa aprova, corrige ou desiste escrevendo no mesmo campo. O navegador do PaxPro fica disponível em uma janela separada. A demonstração inteira pode ser conduzida pelo aplicativo, sem abrir o Codex, usar o terminal ou clicar no PaxPro durante a operação.

Exemplo fictício de um trecho da revisão, após colar uma confirmação que identifica somente a hóspede. No aplicativo, o resumo inclui todos os dados que serão lançados, inclusive fornecedor, localizador, acomodação e valores.

> **Aplicativo** — Ana Souza · Hotel Aurora · 10 a 13 de janeiro de 2027 · 3 diárias. Tarifa total da estadia de R$ 840,00.
>
> **Aplicativo** — Ana aparece como hóspede. Posso registrar esta venda com ela como responsável pela compra?
>
> **Pessoa** — Quem comprou foi Paulo Souza.

O aplicativo mantém Ana como hóspede, confere o cadastro de Paulo no PaxPro e apresenta o resumo corrigido com os dois papéis. A pergunta passa a ser **“Posso lançar assim?”**. Uma resposta como “pode” aprova aquele resumo. Se a resposta trouxer outra correção, o aplicativo atualiza os dados e pede aprovação novamente. Se o documento já identificar os dois papéis, ambos aparecem desde a primeira revisão. A [spec de hospedagem](../criar-venda-hospedagem/spec.md) define os casos de identificação e de dados faltantes.

## Da confirmação ao resultado

| Momento | Comportamento do aplicativo |
| --- | --- |
| Colar a confirmação | A IA extrai os dados presentes. Se faltar o localizador, o aplicativo pede o código. Com ele, consulta a conta esperada usando apenas o localizador como filtro. Uma busca encerrada sem resultados permite começar o rascunho de **Nova venda → Diária de hospedagem**. |
| Encontrar uma reserva | Se for a mesma hospedagem, informa hóspede, hotel, datas e número da venda existente e encerra a tentativa. Se houver dúvida, mostra os dados que diferem e aguarda a resposta por escrito. |
| Revisar a venda nova | Mostra os dados da reserva, do viajante, do comprador e da tarifa. Se o comprador indicado for outra pessoa e faltar um cadastro correspondente, a venda fica pendente. A pergunta indica o dado a resolver. O mesmo vale para campo obrigatório ausente, seleção ambígua ou valor divergente. |
| Aprovar o lançamento | Grava uma vez com título que identifica o **TESTE**, reabre a ficha e confere os dados aprovados, inclusive comprador e valores. Só então informa o número da venda junto com hóspede, hotel e datas. |
| Pedir “cancele essa venda” | Usa o resultado da criação na conversa para localizar a mesma venda fictícia e mostra qual será afetada. Pergunta **“Posso cancelar essa venda de teste no PaxPro?”**. A aprovação vale para essa operação. A ferramenta confere os dois financeiros e aplica os critérios de [cancelamento](../cancelar-venda-de-teste/spec.md). |
| Concluir o cancelamento | Consulta novamente o número. A conversa comunica o cancelamento quando o cartão traz o mesmo número, o mesmo título de teste e **CANCELADA**. A venda permanece no histórico do PaxPro. |

O caso completo tem uma hospedagem, um viajante fictício e nenhum título a pagar ou receber. Se a confirmação trouxer mais de uma hospedagem, outro produto ou mais de um hóspede, o aplicativo explica o limite antes de oferecer a gravação. Uma pessoa identificada apenas como compradora não conta como segundo hóspede.

Uma tarifa informada para a estadia e um título financeiro são dados distintos. Se a venda tiver outro produto, outro viajante ou um título em qualquer dos dois financeiros, o aplicativo explica o que encontrou e interrompe o cancelamento antes de remover itens. O efeito apresentado é o cancelamento do registro no PaxPro. A reserva junto ao hotel e eventuais reembolsos ficam fora dessa operação.

## Execução e recuperação

- **Interface e IA.** A conversa mantém a operação em andamento, o resumo atual e a pergunta que aguarda resposta. A IA interpreta o texto. A aplicação vincula a autorização à conta, à reserva, à operação e à versão do resumo. Se uma correção mudar o localizador, o hotel, o hóspede ou as datas, a ferramenta refaz a conferência de duplicidade antes de pedir aprovação. Um “pode” reenviado depois da gravação não cria outra venda.
- **Playwright.** O código segue os passos dos playbooks e lê os valores exibidos pelo PaxPro. Usar uma janela visível permite acompanhar a execução ao trazê-la para a frente ou deixá-la minimizada. Consideramos o modo *headless* para execução em segundo plano. Para a demo, a janela visível permite inspecionar o lançamento diretamente. A separação entre extração por IA e ações em código segue o [ADR 0001](../../adr/0001-extrair-confirmacao-com-ia.md).
- **Falhas.** Se a janela for fechada ou a sessão expirar, a conversa informa em que ponto parou. Antes de qualquer tentativa de salvar, o aplicativo registra localmente a operação em andamento. Se a resposta do PaxPro se perder, consulta pelo número da venda ou, na criação sem número, pelo localizador. Enquanto a gravação estiver incerta, o resultado exibido é **pendente de conferência**. A retomada confere o registro antes de permitir outra tentativa.
- **Instalação.** O app instalado inicia a interface e a automação localmente. A configuração local fornece o acesso à conta de demonstração e à API de IA. Credenciais ficam fora da conversa, do texto enviado ao modelo e dos registros de execução. Framework da interface, empacotamento para Windows e modelo específico são escolhas de implementação.

## Como verificar

O [aceite no Windows](aceite.md) descreve a prova de ponta a ponta com o aplicativo instalado. A apresentação pode usar os dois fluxos em sequência. Reenviar um e-mail, corrigir o comprador ou fechar a janela são formas de verificar comportamentos específicos, a critério de quem apresenta. A cobertura da demo se limita ao texto colado e às duas operações com hospedagem. Integração com Outlook, planilha mensal, outros produtos e gravação autônoma pertencem à discussão do piloto.

Os testes dos [passos de criação](../criar-venda-hospedagem/spec.md#testes-de-demo-01) e do [cancelamento da venda 127](../cancelar-venda-de-teste/spec.md#teste-de-demo-02) documentam o comportamento observado no PaxPro. Implementação do aplicativo, teste instalado e avaliação por Gil estão pendentes.
