# Venda, pacote e viajantes

O caminho depende de três identificações diferentes: a venda que reúne a operação, o item que descreve o serviço e o viajante a que as informações se aplicam. Na venda aérea examinada havia vários itens de passagem, cada um com seu próprio itinerário e seção **Viajante**. Na hospedagem examinada, a tela apresentava tanto o produto já cadastrado quanto o bloco **Novo item de venda**.

```mermaid
flowchart TD
  A{"Ponto de partida"} -->|Registro existente| B["Buscar Venda → Editar"]
  A -->|Venda avulsa| C["nova venda → dados gerais"]
  A -->|Pacote cadastrado| D["nova venda pacote → Pacote"]
  D --> E["Consultar Bloqueio, Vendidos e Restantes"]
  E --> F["Criar venda disponível"]
  B --> G{"Alterar item existente ou incluir outro?"}
  G -->|Alterar| H["Escolher o item correspondente"]
  G -->|Incluir| I["Novo item de venda"]
  C --> I
  I --> J["Selecionar o tipo de produto"]
  H --> K["Conferir serviço e viajantes do item"]
  J --> K
  K --> L["Resumo Pax ou Resumo Produto → conferir totais"]
```

### Passo a passo de Nova venda

O [mapa de Nova venda](nova-venda.md) acompanha o lançamento desde o botão **nova venda** até o aviso de fechamento. Mostra o que aparece em cada um dos 12 produtos e como acrescentar outro item, trecho ou viajante. [Abrir os fluxogramas no navegador](nova-venda.html)

Em **nova venda**, o cabeçalho oferece **Data da venda**, **Grupo**, **Voucher Status**, **Destino(s) da Viagem**, **Consultor** e **Responsável pela compra**. Em venda existente, **Início da Viagem** e **Fim da viagem** estavam desabilitados. Para hospedagem, as datas editáveis ficam no item. O seletor de status do voucher oferecia **Não disponível**, **Pendente**, **Pendente fornecedor**, **Pendente de entrega** e **Entregue**. Esse status pertence ao voucher; para identificar vendas abertas ou fechadas, consulte o [painel](busca.md).

Depois de selecionar um dos [tipos de produto](produtos.md), a tela oferece associação ao orçamento do atendimento, dados do serviço e seção de viajante. No item existente inspecionado, o tipo estava bloqueado. Use a posição do item, o tipo e os dados do serviço para distingui-lo de outro item da mesma venda.

### Viajantes

**Responsável pela compra** fica no cabeçalho. **Viajante** fica dentro do produto. A tela oferece **Adicionar Viajante**, **Adicionar Viajante copiando Valores desta Venda** e **Remover Viajante**. Também exibe **Descrição dos serviços** e **Observações**. Na venda aérea havia ainda um comando para adicionar trechos ao itinerário. O rótulo do comando distingue a inclusão de um trecho da inclusão de outra pessoa.

### Pacote cadastrado

A entrada **nova venda pacote** abre **Venda de Pacote**. A tela pede **Pacote** e apresenta **Bloqueio**, **Vendidos** e **Restantes** desabilitados, seguidos de **Criar venda**. Já **Pacote turístico** é uma opção dentro de **Novo item de venda**, com campos como **Nome do Pacote**, **Transporte** e **Subproduto**. São entradas diferentes e pedem informações diferentes.

## Evidência e limites

Formulários avulso e de pacote abertos em 04/12/2026. A seleção de produto foi exercitada em rascunhos. O bloqueio por disponibilidade, o que **Criar venda** persiste e os efeitos de mudar **Voucher Status** permanecem sem teste. [Inventário de Vendas](README.md)

Em 07/12/2026, a exploração incluiu rascunhos com múltiplos itens, cópia da tarifa de hospedagem entre viajantes e validações de fechamento com a rede bloqueada. Os resultados e limites de cada caminho estão no [mapa de Nova venda](nova-venda.md).
