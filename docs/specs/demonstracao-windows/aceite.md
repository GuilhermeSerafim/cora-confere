# Aceite da demonstração no Windows

**Estado em 08/12/2026: execução no aplicativo instalado pendente.** A demonstração apresenta a rotina de lançamento de vendas no PaxPro a partir de uma confirmação fictícia de hospedagem. Quem apresenta instala e abre o aplicativo no próprio PC Windows e conduz a execução pela interface dele, sem comandos no chat do Codex.

| Etapa | Ação na apresentação | O que conferir |
| --- | --- | --- |
| 1. Criar | Colar uma confirmação fictícia de uma hospedagem com um viajante e localizador novo. Revisar os dados extraídos e aprovar o lançamento. | O aplicativo exibe o número atribuído. No PaxPro, existe uma única venda com os dados aprovados. Guardar o número desta execução. [Critérios de DEMO-01](../criar-venda-hospedagem/spec.md) |
| 2. Cancelar | Solicitar pelo aplicativo o cancelamento da **mesma venda**, no caso sem títulos financeiros. | O aplicativo informa a conclusão após conferir no PaxPro o mesmo número, título de teste e status **CANCELADA**. [Critérios de DEMO-02](../cancelar-venda-de-teste/spec.md) |

## Evidência do produto instalado

Registrar a versão instalada, a data, o número da venda e o resultado de cada etapa. Anexar uma captura ou gravação que permita comparar o resultado do aplicativo com o registro no PaxPro. Se apenas uma etapa passar, registrar o seu resultado e manter a outra pendente. Os testes anteriores dos playbooks têm seus próprios registros nas duas especificações.

## Avaliação pela agência

Depois de assistir à demonstração, Gil avalia se a rotina resolve seu trabalho e quais ajustes seriam necessários. A planilha mensal fica fora da demo. Os tipos de venda cobertos pelo piloto pago e as condições de gravação automática dependem de acordo com a agência. [Perguntas da descoberta](../../context/perguntas-e-resultados.md) · [Condições comerciais apresentadas](../../context/proposta-inicial-paxpro.md#condições-comerciais-apresentadas)
