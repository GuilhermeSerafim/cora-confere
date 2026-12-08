# Documentação do piloto PaxPro

Comece pelo [índice das especificações](specs/README.md). Nele estão os critérios de criação, os de cancelamento e o roteiro para conferir os dois no aplicativo instalado.

Registre decisões internas pelo conteúdo e pela data, sem atribuição pessoal. Ao documentar o tempo gasto pela agência, indique a tarefa e o trecho da call ou a medição que sustenta o número.

| Local | O que registrar | Quando atualizar |
| --- | --- | --- |
| [Perguntas para Gil e resultados da rotina](context/perguntas-e-resultados.md) | O que a call e o PaxPro mostram, o ganho que Gil procura e como medi-lo. | Em conversa posterior sobre o fechamento e ao medir o resultado do piloto. |
| Brainstorming em `docs/superpowers/specs/` | Um design datado por iniciativa, com a experiência proposta, alternativas e referências às regras vigentes. [Design da demonstração no Windows](superpowers/specs/2026-12-08-demonstracao-windows-design.md) | Durante a discussão e a revisão do design. |
| [SDD ancorado](specs/README.md) | Regras vigentes por capacidade, cenários de aceite e evidências. O aceite no Windows verifica as duas operações juntas. | Quando uma decisão aprovada muda uma regra, atualizar a capacidade afetada. Ao testar, registrar o resultado observado e identificar separadamente o aceite de Gil. |
| Writing Plans em `docs/superpowers/plans/` | Um plano datado que referencia o design aprovado e os requisitos do SDD e organiza as tarefas de implementação e verificação. | Após a aprovação do design, ao planejar a implementação. |
| [Decisões de arquitetura](adr/0001-extrair-confirmacao-com-ia.md) | Um ADR numerado por escolha técnica com consequências duradouras. Registre estado, contexto, alternativas, decisão, consequências e requisitos afetados. | Quando houver uma escolha a explicar. Se ela mudar depois de aceita, registre o novo ADR e vincule os dois pelo estado de substituição. |
| [Manual de Vendas do PaxPro](paxpro/vendas/README.md) | Caminhos, campos, resultados dos testes de interface e limites da observação. | Ao verificar uma tela ou comportamento que afete a rotina. |
| [Como criar e confirmar os playbooks](playbooks/README.md) | Guia, SOP para agentes, versão Word e capturas de cada operação. O índice aponta para os resultados dos testes na especificação. | Ao mapear uma rotina, confirmar seus caminhos ou publicar um procedimento. |

O [resumo da descoberta](context/perguntas-e-resultados.md) registra o combinado com Gil e os minutos correspondentes da reunião. Na pasta local `docs/context/`, `meet-descoberta-gil.txt` contém a transcrição integral e `gil-travel-paxpro.md` reúne as hipóteses anteriores à reunião.

Preserve DEMO-01 e DEMO-02 ao revisar as capacidades atuais. H01–H03 identificam o cenário histórico da [proposta apresentada na reunião](context/proposta-inicial-paxpro.md). A próxima decisão de arquitetura recebe o número `0002`.

Referências de formato: [especificações vivas em SDD](https://www.ibm.com/think/topics/spec-driven-development) e [registros de decisão de arquitetura](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions).
