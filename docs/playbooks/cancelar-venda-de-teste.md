# Cancelar uma venda de teste de hospedagem no PaxPro

**Procedimento da demonstração · 5 etapas · Verificado em 08/12/2026**

Use este procedimento para cancelar no PaxPro uma venda fictícia com uma hospedagem e um viajante. A venda fica no histórico da agência. **O cancelamento termina quando a busca pelo número mostra o mesmo cartão com a palavra CANCELADA.**

## Fluxo da demonstração

```mermaid
flowchart TD
    A["Identificar a venda"] --> B{"O que a conferência mostra?"}
    B -->|Já cancelada| C["Informar e encerrar"]
    B -->|Título ou dúvida| D["Pausar para revisão"]
    B -->|Ativa e sem títulos| E["Remover viajante e cancelar item"]
    E --> F["Salvar e conferir CANCELADA"]
```

## O que ter em mãos

Use a sessão da conta da agência, o número atribuído pelo PaxPro e o comprovante da criação do teste. Tenha o título de teste, o localizador da reserva, o hóspede e as datas para reconhecer a hospedagem. A autorização do teste deve cobrir o cancelamento desse registro. Registre o número e o resultado na pasta privada da execução.

### 1. Encontrar a hospedagem certa

Em **Vendas → Buscar Venda**, use **No. Venda** como único critério e clique em **Buscar Vendas**. Compare número e título no cartão. Se o cartão correto já exibir **CANCELADA**, registre o resultado e encerre. Para uma venda ativa, abra **Editar** e confira localizador, hóspede, datas e quantidade de produtos. Se algo divergir, pause. Volte à lista sem mudar dados e localize o mesmo cartão.

### 2. Conferir se há títulos dos dois lados

No cartão, clique em **Financeiro Cliente**. Isso abre **Pagamento Cliente Agência**. Confira **Total de títulos** e procure as linhas de títulos ou parcelas. Em seguida, abra **Pagamento Fornecedor Agência**. Se aparecer o aviso de que salvar fechará a venda, confira o número e o texto antes de dar **Ok**. Esse clique pode gravar a venda durante a troca de tela.

No **Resumo Fornecedor (BRL)**, confira **Títulos** e as linhas da reserva. Continue quando os dois lados estiverem zerados e sem linhas lançadas. Se encontrar um título, um valor sem explicação ou uma tela que não carregou, pare e registre em qual lado ocorreu. **Adicionar Novo Título** cria um lançamento e não faz parte da consulta.

![Na venda 127, Títulos e Pago estavam zerados no resumo do fornecedor.](imagens/cancelar-venda-de-teste/financeiro-fornecedor.png)

### 3. Remover o viajante da hospedagem

Clique em **Voltar Venda**. Dentro do produto, localize o viajante de teste e clique na lixeira **Remover Viajante**. O PaxPro pergunta **Deseja realmente remover este item?**. Dê **Ok**. O nome pode continuar visível. A mensagem **Contato desabilitado, reabilitar?** confirma a mudança na ficha.

![Mensagem exibida após remover o viajante da hospedagem.](imagens/cancelar-venda-de-teste/viajante-desabilitado.png)

### 4. Cancelar o produto e salvar a venda

Na barra da **Diária de hospedagem**, clique no **X** à direita, identificado como **Cancelar**. O aviso menciona a possibilidade de reimportar um item importado. Confirme com **Ok** e confira se o comando mudou para **Reabrir**. Se a venda tiver outro produto, interrompa o teste antes de qualquer remoção.

![O X na extremidade direita da barra verde cancela o item de hospedagem.](imagens/cancelar-venda-de-teste/cancelar-item.png)

Clique uma vez em **Salvar venda**. Na venda 127, o PaxPro avisou que salvar resultaria no fechamento da venda. Após **Ok**, exibiu **Venda salva com sucesso.** Se a mensagem desaparecer ou a conexão cair, siga para a busca de conferência antes de tentar salvar novamente.

### 5. Conferir o cancelamento no histórico

Em **Vendas → Buscar Venda**, pesquise novamente por **No. Venda**. O cartão deve trazer o mesmo número, o título fictício e **CANCELADA**. Registre o resultado. Se o cartão continuar ativo, não aparecer ou trouxer outro número, registre o cancelamento como pendente de conferência.

![Cartão da venda 127 após o cancelamento, encontrado pelo número.](imagens/cancelar-venda-de-teste/venda-cancelada.png)

## Exemplo verificado

Em 08/12/2026, a venda **127 — TESTE HOSPEDAGEM** tinha o localizador `TESTE-HOSP-0712-2304`, um viajante, uma hospedagem e R$ 0,00. Os dois financeiros estavam sem títulos. Após remover o viajante, cancelar o item e salvar, uma nova busca retornou um único cartão cinza com **CANCELADA**. Se essa mesma solicitação chegar outra vez, basta informar que a venda 127 já consta como cancelada.

O procedimento cobre o registro no PaxPro. A aula descreve também um caminho com baixa e exclusão de títulos. Essa parte continua em revisão e não foi necessária na venda 127. [Fluxo, minutagem da aula e evidências](fluxos/cancelar-venda-de-teste.md)
