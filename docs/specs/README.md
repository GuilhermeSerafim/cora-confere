# Especificações do produto

| O que você quer consultar? | Documento |
| --- | --- |
| Como funciona o aplicativo instalado e o que a pessoa vê na conversa? | [Design da demonstração no Windows](demonstracao-windows/spec.md) |
| O que acontece ao colar uma confirmação de hotel e aprovar o lançamento? | [DEMO-01 · Criar uma venda de hospedagem](criar-venda-hospedagem/spec.md) |
| Quando a ferramenta pode cancelar uma venda fictícia e como comprova o resultado? | [DEMO-02 · Cancelar uma venda de teste](cancelar-venda-de-teste/spec.md) |
| Como verificar os dois fluxos no aplicativo instalado no PC? | [Aceite da demonstração no Windows](demonstracao-windows/aceite.md) |

Cada operação tem uma pasta com um `spec.md`. Nele ficam o comportamento esperado, os cenários de aceite e as evidências dos testes daquela operação. Quando um teste atravessa mais de uma operação, o roteiro liga os requisitos pelos seus identificadores. Os passos para operar a interface ficam nos [playbooks](../playbooks/README.md). A [proposta apresentada na reunião](../context/proposta-inicial-paxpro.md) preserva H01–H03 e as condições comerciais.

A organização por capacidade segue a convenção do OpenSpec. Os cenários explicitam a condição inicial, a ação e o resultado observável, conforme o modelo do GitHub Spec Kit. [OpenSpec · organização das especificações](https://openspec.dev/docs/schemas/spec-driven) · [GitHub Spec Kit · modelo de especificação](https://github.com/github/spec-kit/blob/main/templates/spec-template.md)
