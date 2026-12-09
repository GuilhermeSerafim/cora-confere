# Cora Confere

A Cora é uma assistente de IA para equipes de agências de viagens. Ela ajuda a transformar os dados de uma reserva em uma venda conferida no sistema da agência. O objetivo é devolver à equipe tempo para atender viajantes, retomar propostas e prospectar clientes.

[Experimentar a Cora com uma reserva fictícia](https://cora-confere.vercel.app/#conversa)

## Como o projeto começou

O projeto nasceu de uma conversa com uma agência de viagens sobre o fechamento do mês. Para saber o que havia vendido, a responsável pela agência voltava às confirmações dos fornecedores e montava uma planilha, venda por venda. Quando um lançamento ficava para depois, ela precisava reconstruir a operação antes de conseguir conferir os números.

Escolhemos uma parte desse trabalho para começar. A primeira ideia era aproveitar a confirmação de um hotel para preencher uma venda já aberta no PaxPro, o sistema de gestão usado pela agência. Ao mapear as telas e testar o procedimento, o piloto passou a cobrir também a criação de uma venda de hospedagem e a conferência da ficha depois de salva.

## Uma reserva nas mãos da Cora

Na demonstração do site, Ana Souza vai se hospedar no Hotel Aurora por três diárias, no total de R$ 840. O hotel confirmou quem vai viajar. Para o lançamento, ainda falta saber quem comprou. A Cora faz essa pergunta à equipe, que pode indicar Paulo Souza como comprador, conferir o resumo e aprovar. A conversa termina com o número da venda simulada.

No protótipo para Windows, a mesma preocupação orienta o trabalho no PaxPro. A Cora consulta o localizador para evitar duplicatas, apresenta os dados para revisão e aguarda a aprovação. Depois de salvar, reabre a ficha para conferir o que ficou registrado. A criação e o cancelamento de vendas fictícias já foram testados no sistema.

Hospedagem é a primeira rotina. Queremos levar a Cora a outros sistemas de gestão e ampliar sua autonomia à medida que cada agência escolha quais tarefas delegar. Para avaliar o piloto, vamos comparar o tempo que a equipe leva para conferir uma venda com e sem a Cora, incluindo as correções.

## Testes e entregas

Cada pull request para a `main` passa pelo check **CI aprovado**. Mudanças da demo executam os testes em Windows com dados fictícios. Mudanças da landing executam lint, build e testes de navegador sobre o site gerado. Alterações nas dependências Python ou no empacotamento também geram e instalam o executável em um Windows limpo.

A Vercel prepara a prévia da landing no pull request e publica a versão integrada à `main`. O workflow **Conferir landing publicada** acompanha o resultado da Vercel para aquele commit e abre o endereço público da Cora.

Para preparar uma entrega Windows, crie uma tag de versão no commit testado da `main` e execute o [workflow de release](.github/workflows/windows-release.yml) a partir da `main`, informando a tag. Use o instalador anexado ao rascunho para fazer o [ensaio de criação e cancelamento](docs/specs/demonstracao-windows/aceite.md). Publique o mesmo rascunho depois da conferência. As credenciais do PaxPro e da OpenAI ficam no PC do ensaio.

## Documentação

- [Especificações do piloto e critérios de aceite no Windows](docs/specs/README.md)
- [Passo a passo de uma venda de hospedagem no PaxPro](docs/playbooks/criar-venda-hospedagem/criar-venda-hospedagem.md)
- [Mapa da tela de nova venda](docs/paxpro/vendas/nova-venda.md)
- [Decisão técnica sobre a leitura das confirmações com IA](docs/adr/0001-extrair-confirmacao-com-ia.md)
- [Como os procedimentos são testados e revisados](docs/playbooks/README.md)
- [Índice da documentação](docs/README.md)
