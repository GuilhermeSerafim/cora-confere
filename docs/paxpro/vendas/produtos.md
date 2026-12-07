# Produtos de venda no PaxPro

[Voltar ao índice de Vendas](README.md)

Em **Vendas → nova venda**, use **Selecione o item de venda** para abrir o formulário do serviço. O tipo escolhido determina quais campos aparecem no item. A tabela agrupa as 12 opções visíveis por uso operacional e conserva os nomes do seletor.

| Família | Opção no seletor | Campos que identificam o serviço |
| --- | --- | --- |
| Transporte | **Passagem aérea** | **Companhia aérea (Fornecedor de Serviço)**, **Localizador**, **Data de Emissão**, **Destino** e **Itinerário**. |
| Transporte | **Rodoviário** | **Descrição**, **Reserva**, **Data de Emissão**, **Destino** e **Itinerário**. |
| Transporte | **Trem** | A seção aberta se chama **Ferroviário** e apresenta **Descrição**, **Reserva**, **Data de Emissão**, **Destino** e **Itinerário**. |
| Transporte | **Aluguel de veículo** | A seção aberta se chama **Aluguel de Carros** e apresenta **Categoria do carro**, **Reserva**, **Local retirada**, **Data/Hora retirada**, **Local devolução** e **Data/Hora devolução**. |
| Estadia e cruzeiro | **Diária de hospedagem** | **Hotel (Fornecedor de Serviço)**, **Check-in**, **Check-out**, **Diária(s)**, **Reserva**, **Acomodação**, **Categoria** e **Regime**. [Guia de diária de hospedagem](hospedagem.md) |
| Estadia e cruzeiro | **Cruzeiro** | **Navio**, **Início**, **Fim**, **Reserva**, **Número da cabine**, **Tipo da cabine**, **Acomodação** e **Regime**. |
| Atividades e educação | **Passeio** | **Nome do Passeio**, **Início**, **Fim**, **Serviços inclusos**, **Reserva** e **Destino**. |
| Atividades e educação | **Ingresso** | **Reserva**, **Emissão**, **Data de utilização**, opção **Não informar o horário** e **Destino**. |
| Atividades e educação | **Educacional** | **Escola (Fornecedor de Serviço)**, **Tipo do produto educacional**, **Idioma**, **Cidade**, **País**, **Reserva**, **Início** e **Fim**. |
| Seguro, pacote e outros | **Seguro viagem** | **Seguro**, **Emissão**, **Início**, **Fim**, **Reserva** e **Destino**. |
| Seguro, pacote e outros | **Pacote turístico** | **Nome do Pacote**, **Transporte**, **Destino**, **Emissão**, **Início**, **Fim**, **Reserva**, **Serviços inclusos** e **Subproduto**. |
| Seguro, pacote e outros | **Outros** | **Descrição**, **Tipo do Produto**, **Reserva**, **Destino**, **Serviços inclusos**, **Emissão**, **Início** e **Fim**. |

Os formulários exibiram **Fornecedor** e um controle separado de **Fornecedor de Serviço**. O segundo traz indicação de companhia aérea, hotel ou escola nos respectivos itens.

## Número da venda, localizador e reserva

- **Número da venda** identifica o registro no PaxPro. Use **No. Venda** em **Buscar Venda** quando tiver esse número.
- **Localizador** é o campo exibido no item **Passagem aérea**. No itinerário aéreo existente, a interface mostrou **Origem**, **Saída**, **Chegada**, **Voo** e **Adicionar**, seguidos pela seção **Viajante**.
- **Reserva** é o campo de código no formulário dos outros 11 tipos observados. A busca reúne os dois nomes no filtro **Reserva/Localizador**.

## Item Pacote turístico e venda pacote

**Pacote turístico** é uma opção de item dentro de **nova venda**. **Nova venda pacote** é uma entrada própria no painel de **Vendas**. Para registrar o serviço de pacote como item de uma venda, escolha **Pacote turístico** no seletor. Para abrir a venda pela entrada específica de pacotes, use **nova venda pacote** no painel.

```mermaid
flowchart TD
    A["Abrir o painel de Vendas"] --> B{"Qual registro você precisa abrir?"}
    B -->|Venda existente| C{"Tem o número da venda no PaxPro?"}
    C -->|Sim| D["Em Buscar Venda, informar No. Venda"]
    C -->|Tenho o código do item| E["Em Buscar Venda, informar Reserva/Localizador"]
    C -->|Sem código| F["Em Buscar Venda, usar data ou outro filtro disponível"]
    B -->|Nova venda com item de serviço| G["Abrir nova venda"]
    G --> H{"O serviço é um pacote turístico?"}
    H -->|Sim| I["Selecionar Pacote turístico no item"]
    H -->|Não| J["Selecionar o tipo de serviço na tabela"]
    B -->|Nova venda pela entrada de pacotes| K["Abrir nova venda pacote no painel"]
```

## Evidência e limites

Em 04/12/2026, os 12 tipos foram selecionados individualmente no formulário em branco de **nova venda**, sem gravação. Uma venda aérea existente foi aberta para leitura dos controles de **Itinerário** e **Viajante**. O painel exibiu a entrada **nova venda pacote**.

Em 07/12/2026, **Adicionar** e **Remover** foram exercitados em itinerários de Passagem aérea, Rodoviário e Trem. Os campos sinalizados no navegador e as diferenças ao trocar o tipo estão no [mapa de Nova venda](nova-venda.md). A aceitação dos dados pelo servidor, a persistência, os efeitos financeiros e a gravação pela entrada **nova venda pacote** continuam sem confirmação.
