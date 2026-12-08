# Documentação do piloto PaxPro

Comece pela [especificação de lançamento de hospedagem](specs/hospedagem-paxpro.md). Ela identifica o fluxo escolhido para a demonstração, os cenários de aceite e as perguntas em aberto para a conversa com Gil.

Registre decisões internas pelo conteúdo e pela data, sem atribuição pessoal. Ao documentar o tempo gasto pela agência, indique a tarefa e o trecho da call ou a medição que sustenta o número.

| Local | O que registrar | Quando atualizar |
| --- | --- | --- |
| [Perguntas para Gil e resultados da rotina](context/perguntas-e-resultados.md) | O que a call e o PaxPro mostram, o ganho que Gil procura e como medi-lo. | Em conversa posterior sobre o fechamento e ao medir o resultado do piloto. |
| [Especificações](specs/hospedagem-paxpro.md) | Uma especificação por rotina, com escopo, ator, entrada, resultado esperado, origem da regra, exceções e cenários verificáveis. | Antes de implementar uma mudança de comportamento. Ao testar, acrescente o resultado observado e a data ou o link para o teste. Identifique separadamente o aceite de Gil. |
| [Decisões de arquitetura](adr/0001-extrair-confirmacao-com-ia.md) | Um ADR numerado por escolha técnica com consequências duradouras. Registre estado, contexto, alternativas, decisão, consequências e requisitos afetados. | Quando houver uma escolha a explicar. Se ela mudar depois de aceita, registre o novo ADR e vincule os dois pelo estado de substituição. |
| [Manual de Vendas do PaxPro](paxpro/vendas/README.md) | Caminhos, campos, resultados dos testes de interface e limites da observação. | Ao verificar uma tela ou comportamento que afete a rotina. |
| [Como criar e confirmar os playbooks](playbooks/README.md) | Guia, SOP para agentes, versão Word e capturas de cada operação. O índice aponta para os resultados dos testes na especificação. | Ao mapear uma rotina, confirmar seus caminhos ou publicar um procedimento. |

O [resumo da descoberta](context/perguntas-e-resultados.md) registra o combinado com Gil e os minutos correspondentes da reunião. Na pasta local `docs/context/`, `meet-descoberta-gil.txt` contém a transcrição integral e `gil-travel-paxpro.md` reúne as hipóteses anteriores à reunião.

Na próxima revisão, preserve os identificadores H01–H03 para que os resultados dos testes continuem ligados às regras correspondentes. Uma nova rotina pode ganhar seu próprio arquivo em `specs/`. A próxima decisão de arquitetura recebe o número `0002`.

Referências de formato: [especificações vivas em SDD](https://www.ibm.com/think/topics/spec-driven-development) e [registros de decisão de arquitetura](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).
