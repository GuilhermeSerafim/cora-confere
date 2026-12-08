# Diária de hospedagem no PaxPro

[Voltar ao índice de Vendas](README.md)

## Abrir o item de hospedagem

1. Em **Vendas → Buscar Venda**, pesquise pelo **No. Venda** e confira o número no cartão. O filtro **Produtos → Diária de hospedagem** ajuda a localizar exemplos. **Reserva/Localizador** é um filtro distinto do número interno do PaxPro. [Guia de busca de vendas](busca.md)
2. Selecione **Editar** no cartão. O cabeçalho concentra os dados gerais e cada produto tem seu próprio item.
3. Para atualizar uma reserva, localize a hospedagem cadastrada. No registro inspecionado, **Selecione o item de venda** exibia **Diária de hospedagem** com o tipo bloqueado. A tela também oferecia o bloco **Novo item de venda**.
4. Para iniciar uma venda inteira, abra **Vendas → nova venda**. O cabeçalho tem **Data da venda**, **Consultor**, **Responsável pela compra** e **Destino(s) da Viagem**, entre outros controles. Selecione **Diária de hospedagem** no novo item para exibir o formulário do hotel e a seção de viajante.

```mermaid
flowchart TD
    A["Abrir Vendas"] --> B{"A venda já existe no PaxPro?"}
    B -->|Sim| C["Buscar pelo No. Venda e conferir o cartão"]
    C --> D{"Apareceu o cartão com o número esperado?"}
    D -->|Não| E["Rever os critérios da busca antes de abrir um cartão"]
    D -->|Sim| F["Abrir Editar"]
    F --> G{"Adicionar ou atualizar?"}
    G -->|Atualizar| U{"Um único item corresponde à reserva?"}
    U -->|Sim| H["Abrir o item Diária de hospedagem"]
    U -->|Nenhum ou vários| X["Encaminhar para revisão no piloto"]
    G -->|Adicionar| I["Usar Novo item de venda"]
    B -->|Não| J["Abrir nova venda"]
    J --> K["Selecionar Diária de hospedagem no novo item"]
    I --> K
    H --> L["Conferir hotel, datas, reserva e diárias"]
    K --> L
```

## Campos e comportamento observado

| Informação | Controle no PaxPro | O que se viu |
| --- | --- | --- |
| Hotel | **Hotel (Fornecedor de Serviço)** | Digitar parte de um nome no formulário novo retornou uma sugestão de cadastro. **Fornecedor** é um campo separado. |
| Entrada e saída | **Check-in** e **Check-out** | Cada controle tem data e hora separadas. **Emissão** tem campo próprio. |
| Código da reserva | **Reserva** | Caixa de texto dentro do item de hospedagem. |
| Número de noites | **Diária(s)** | Controle desabilitado que exibiu a quantidade calculada após a seleção das datas no teste. |

No teste do formulário novo, digitar as datas e sair do campo com Tab deixou **Check-in** e **Check-out** em 10/01/2027. Ao selecionar 13/01/2027 no calendário para a saída, a tela exibiu entrada em 10/01/2027, saída em 13/01/2027 e **3** diárias. Após mexer no calendário, confira as duas datas e **Diária(s)** na tela.

O item também apresenta **Acomodação**, **Categoria**, **Regime**, **Serviços inclusos**, **Destino**, **Viajante**, **Descrição dos serviços** e **Observações**. **Salvar venda** aparece junto aos totais, no fim do formulário. Na venda existente havia ações distintas de pagamento entre cliente, agência e fornecedor.

## Entrada por importação

**Importar**, dentro da venda, abre **Importação de Vendas**. A tela exibiu os integradores CATIVA, e-htl, RexturAdvance e Transpac, os campos **Data da venda** e **Identificador da venda** e o botão **Avançar**. A compatibilidade com o fornecedor de uma confirmação permanece em aberto.

## Controles propostos para o piloto

- Trabalhar com uma confirmação fictícia e revisar as alterações antes de salvar. A IA interpretaria a confirmação. A automação conferiria a venda e o item, resolveria o cadastro de hotel e compararia os valores recebidos com os exibidos.
- Encaminhar para revisão a escolha entre itens plausíveis ou entre cadastros de hotel ambíguos. Preservar o fornecedor comercial informado.
- Preencher os dados recebidos, preservar as horas existentes quando a confirmação trouxer apenas datas e preservar **Reserva** quando o código estiver ausente. Reler **Check-in** e **Check-out** depois da interação e usar **Diária(s)** como conferência.
- Antes de automatizar a criação de uma venda inteira, definir de onde vêm os dados do cabeçalho e confirmar quais são exigidos.

[Especificação e cenários de aceite](../../specs/criar-venda-hospedagem/spec.md)

## Evidência e limites

Inspeção de 04/12/2026 na interface autenticada da agência. Uma venda existente foi aberta para leitura. A busca de cadastro do hotel e a interação com o calendário foram testadas em uma nova venda sem gravação. A navegação terminou no módulo **Vendas**.

**Salvar venda**, **Avançar** na importação e as ações de pagamento ficaram sem execução. Permanecem por verificar os campos obrigatórios no envio, a persistência, os efeitos financeiros, a execução completa do piloto, a gravação em venda de teste e o tratamento de uma confirmação real. A venda existente também deixa em aberto quando a agência recebeu a confirmação do fornecedor.
