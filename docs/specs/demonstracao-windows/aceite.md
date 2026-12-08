# Aceite da demonstração no Windows

**Estado em 08/12/2026: execução no aplicativo instalado pendente.** Quem apresenta instala e abre o aplicativo no próprio PC Windows. Com a conta de demonstração e a API configuradas, conduz o teste pela conversa e pode trazer a janela do PaxPro para a frente a qualquer momento. [Design da demonstração](spec.md)

| Etapa | Ação na apresentação | O que conferir |
| --- | --- | --- |
| 1. Criar | Colar uma confirmação fictícia de uma hospedagem com um viajante e localizador novo. Revisar os dados extraídos e aprovar o lançamento. | O aplicativo exibe o número atribuído. No PaxPro, existe uma única venda com os dados aprovados. Guardar o número desta execução. [Critérios de DEMO-01](../criar-venda-hospedagem/spec.md) |
| 2. Cancelar | Pedir na conversa o cancelamento da **mesma venda**, no caso sem títulos financeiros. Conferir a identificação apresentada e responder à pergunta autorizando o cancelamento. | O aplicativo informa a conclusão após conferir no PaxPro o mesmo número, título de teste e status **CANCELADA**. [Critérios de DEMO-02](../cancelar-venda-de-teste/spec.md) |

Para verificar uma correção na conversa, usar uma confirmação fictícia que omita o comprador e responder à pergunta com o nome de outro comprador identificável na conta. O resumo deve manter o hóspede original, mostrar o novo comprador e aguardar aprovação. Ao reabrir a venda, os dois papéis devem coincidir com o resumo aprovado. Esse cenário verifica o produto e pode ser exercitado separadamente da apresentação.

## Evidência do produto instalado

Registrar a versão instalada, a data, o número da venda e o resultado de cada etapa. Anexar uma captura ou gravação que permita comparar o resultado do aplicativo com o registro no PaxPro. Se apenas uma etapa passar, registrar o seu resultado e manter a outra pendente. Os testes anteriores dos playbooks têm seus próprios registros nas duas especificações.

## Avaliação pela agência

Depois de assistir à demonstração, Gil avalia se a rotina resolve seu trabalho e quais ajustes seriam necessários. A planilha mensal fica fora da demo. Os tipos de venda cobertos pelo piloto pago e as condições de gravação automática dependem de acordo com a agência. [Perguntas da descoberta](../../context/perguntas-e-resultados.md) · [Condições comerciais apresentadas](../../context/proposta-inicial-paxpro.md#condições-comerciais-apresentadas)
