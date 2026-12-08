# Aplicativo de demonstração no Windows

**Design para revisão · 08/12/2026.** Quem apresenta instala o aplicativo no próprio PC Windows, cola o texto fictício de uma confirmação de hotel e conduz a operação em português. O que Gil deve poder avaliar é se consegue conferir os dados que vieram do e-mail, corrigir um erro e reconhecer a venda que ficou gravada no PaxPro. Uma segunda operação permite cancelar o registro de teste.

## O que aparece na conversa

A tela tem a conversa e um campo para escrever. A pergunta sobre o próximo passo aparece logo abaixo do resumo. A pessoa aprova, corrige ou desiste escrevendo no mesmo campo. O navegador do PaxPro fica disponível em uma janela separada. A demonstração inteira pode ser conduzida pelo aplicativo, sem abrir o Codex, usar o terminal ou clicar no PaxPro durante a operação.

Se faltar o localizador, a conversa pede o código da reserva para poder consultá-la. Durante a revisão, o título identifica a venda como **TESTE** e acompanha a gravação no PaxPro.

Exemplo fictício de um trecho da revisão, após colar uma confirmação que identifica somente a hóspede. No aplicativo, o resumo inclui todos os dados que serão lançados, inclusive fornecedor, localizador, acomodação e valores.

> **Aplicativo** — Ana Souza · Hotel Aurora · 10 a 13 de janeiro de 2027 · 3 diárias. Tarifa total da estadia de R$ 840,00.
>
> **Aplicativo** — Ana aparece como hóspede. Posso registrar esta venda com ela como responsável pela compra?
>
> **Pessoa** — Quem comprou foi Paulo Souza.

O resumo corrigido mostra Ana como hóspede e Paulo como responsável pela compra. Abaixo dele aparece **“Posso lançar assim?”**. A pessoa pode responder “pode” ou corrigir outro campo. A regra aprovada para identificar o comprador e os critérios para salvar a venda estão no [SDD de criação de hospedagem](../../specs/criar-venda-hospedagem/spec.md).

## Da criação ao pedido de cancelamento

A conversa aproveita o resultado da criação. Quando a pessoa escreve **“cancele essa venda”**, o aplicativo recupera a venda de teste recém-criada e mostra o hóspede, o hotel, as datas e o número. Abaixo aparece **“Posso cancelar essa venda de teste no PaxPro?”**. Se a pessoa recusar, o pedido termina ali. Se confirmar, o aplicativo executa o procedimento e comunica o resultado verificado. Os critérios para cancelar e a comprovação pelo histórico estão no [SDD de cancelamento](../../specs/cancelar-venda-de-teste/spec.md).

**Proposta em revisão.** A entrada prevista para a demo tem uma hospedagem e um hóspede. Se o texto trouxer dois hóspedes, mais de uma hospedagem ou outro produto, a proposta é explicar o limite antes de oferecer a gravação. Alguém identificado apenas como comprador não conta como segundo hóspede.

## Execução e recuperação

- **Interface e IA.** A conversa mantém a operação em andamento, o resumo atual e a pergunta que aguarda resposta. A IA interpreta o texto. A aplicação vincula a autorização à conta, à reserva, à operação e à versão do resumo. Se uma correção mudar o localizador, o hotel, o hóspede ou as datas, a ferramenta refaz a conferência de duplicidade antes de pedir aprovação. Um “pode” reenviado depois da gravação não cria outra venda.
- **Playwright.** O código segue os passos dos playbooks e lê os valores exibidos pelo PaxPro. Usar uma janela visível permite acompanhar a execução ao trazê-la para a frente ou deixá-la minimizada. Consideramos o modo *headless* para execução em segundo plano. Para a demo, a janela visível permite inspecionar o lançamento diretamente. A separação entre extração por IA e ações em código segue o [ADR 0001](../../adr/0001-extrair-confirmacao-com-ia.md).
- **Falhas.** Se a janela for fechada ou a sessão expirar, a conversa informa em que ponto parou. Antes de qualquer tentativa de salvar, o aplicativo registra localmente a operação em andamento. Se a resposta do PaxPro se perder, consulta pelo número da venda ou, na criação sem número, pelo localizador. Enquanto a gravação estiver incerta, o resultado exibido é **pendente de conferência**. A retomada confere o registro antes de permitir outra tentativa.
- **Instalação.** O app instalado inicia a interface e a automação localmente. A configuração local fornece o acesso à conta de demonstração e à API de IA. Credenciais ficam fora da conversa, do texto enviado ao modelo e dos registros de execução. Framework da interface, empacotamento para Windows e modelo específico são escolhas de implementação.

## Como verificar

O [aceite no Windows](../../specs/demonstracao-windows/aceite.md) descreve a prova de ponta a ponta com o aplicativo instalado. A apresentação pode usar os dois fluxos em sequência. Reenviar um e-mail, corrigir o comprador ou fechar a janela são formas de verificar comportamentos específicos, a critério de quem apresenta. A cobertura da demo se limita ao texto colado e às duas operações com hospedagem. Integração com Outlook, planilha mensal, outros produtos e gravação autônoma pertencem à discussão do piloto.

Implementação do aplicativo, teste instalado e avaliação por Gil estão pendentes.
