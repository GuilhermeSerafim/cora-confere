# Nova venda no PaxPro

**Comece pelo seletor em que você está clicando.** Dentro de uma ficha já aberta, mudar o produto substitui aquela ficha. No bloco vazio **Novo item de venda**, escolher outro produto acrescenta uma ficha à mesma venda. Em **Itinerário**, o botão **Adicionar** acrescenta um trecho. Em **Viajante**, **Adicionar Viajante** acrescenta uma pessoa àquele produto.

[Abrir os fluxogramas no navegador](nova-venda.html) · [Índice de Vendas](README.md)

## Da abertura à conferência

```mermaid
flowchart TD
  A["Vendas → nova venda"] --> B["Cabeçalho da compra"]
  B --> C["Novo item de venda → Selecione o item de venda"]
  C --> D{"Escolheu um produto?"}
  D -->|Sim| E["Abrem a ficha do produto, o campo de orçamento e a seção Viajante"]
  E --> F["Preencher serviço e viajantes conforme os mapas abaixo"]
  F --> G{"Qual é a próxima ação?"}
  G -->|Outro serviço| C
  G -->|Rever o item atual| H["Editar os campos, trocar o tipo, clonar ou cancelar o item"]
  H --> G
  G -->|Conferir a venda| I["Observações, condições gerais, regras, anexo e totais"]
  D -->|Ainda sem item| I
  I -->|Revisar| C
  I -->|Voltar| SA["Aviso sobre alterações não salvas → permanecer ou sair para Vendas"]
  I -->|Salvar venda| J["Aviso de fechamento → ver o mapa de validação"]
```

Na abertura observada, **Data da venda** veio com o dia corrente, **Moeda para conversão** com REAL, **Voucher Status** com Não disponível e **Consultor** preenchido. **Responsável pela compra** veio vazio. O cabeçalho também tem **Grupo** e **Destino(s) da Viagem**. O seletor de documento estava desabilitado. As alternativas do voucher eram **Não disponível**, **Pendente**, **Pendente fornecedor**, **Pendente de entrega** e **Entregue**.

A seleção de cada um dos 12 tipos abriu os fornecedores, a ficha do serviço, **Selecione o orçamento do Atendimento relacionado**, uma seção de viajante e o próximo bloco vazio. A busca de orçamento com o termo “via” exibiu a lista vazia. A associação a um orçamento preenchido fica por verificar. O comprador fica no cabeçalho. Cada viajante e seus valores ficam dentro de um item.

## Trocar, acrescentar, clonar ou retirar um produto

```mermaid
flowchart TD
  S["Há um produto no rascunho"] --> Q{"Em qual controle você clicou?"}
  Q -->|Seletor do próprio item| T["Escolher outro tipo → a ficha anterior sai, a nova ocupa o mesmo lugar"]
  T --> U["Voltando ao aéreo, o Localizador digitado havia sumido"]
  Q -->|Seletor do próximo bloco vazio| A["O item anterior fica e abre uma segunda ficha com viajante próprio"]
  A --> B["Surge outro bloco vazio → repetir para mais itens"]
  Q -->|Clonar Produto| C{"Confirmar a clonagem?"}
  C -->|OK| D["Aparece um segundo produto do mesmo tipo"]
  C -->|Cancelar| K["Voltar ao rascunho"]
  Q -->|Ícone Cancelar do item| X{"Confirmar o cancelamento do item?"}
  X -->|OK| R["Retirar o item do rascunho"]
  X -->|Cancelar| K
```

O teste de troca foi **Passagem aérea → digitar Localizador → Diária de hospedagem → Passagem aérea**, usando sempre o seletor do primeiro item. O localizador voltou vazio. Para testar a inclusão, foi selecionada uma hospedagem no primeiro bloco e uma passagem no segundo. As duas fichas ficaram visíveis. Em venda já gravada, o tipo do item inspecionado estava bloqueado.

**Clonar Produto** pediu confirmação e repetiu o tipo no rascunho. O aviso de **Cancelar** menciona que cancelar um item importado permite sua reimportação, quando aplicável. O ensaio usou itens manuais. A cópia de cada campo preenchido e a reimportação continuam pendentes de verificação.

## Produtos com itinerário

```mermaid
flowchart TD
  P{"Selecione o item de venda"} -->|Passagem aérea| A["Companhia aérea, Localizador e Data de Emissão"]
  P -->|Rodoviário| R["Descrição, Reserva e Data de Emissão"]
  P -->|Trem| T["Abre Ferroviário com Descrição, Reserva e Data de Emissão"]
  A --> V["Trecho aéreo com origem, destino, saída, chegada e voo"]
  R --> J["Trecho terrestre com companhia, classe, origem, destino, saída e chegada"]
  T --> J
  V --> I{"Quantos trechos?"}
  J --> I
  I -->|Mais um| M["Adicionar → surge outra linha e aparecem controles Remover"]
  M --> I
  I -->|Retirar um dos trechos| N["Remover → volta a uma linha quando restava apenas uma outra"]
  N --> I
  I -->|Trechos conferidos| F["Viajante do item → Contato, Recebimento ou Pagamento ao Fornecedor"]
```

Nos três tipos, **Adicionar** foi acionado com uma linha e **Remover** com duas. Com apenas uma linha, não apareceu **Remover**. No aéreo, o código de reserva aparece como **Localizador**. Nos terrestres aparece como **Reserva**. No rodoviário, **Categoria do Assento** e **N. do bilhete** aparecem em **Viajante → Recebimento**. No aéreo, é nesse mesmo painel que se abre **Remarcação**.

## Hospedagem, veículo, cruzeiro e pacote

```mermaid
flowchart TD
  P{"Selecione o item de venda"} -->|Diária de hospedagem| H["Hotel, emissão, reserva, acomodação, categoria, regime e serviços inclusos"]
  H --> HD["Check-in e check-out com data e hora → Diária(s) calculada"]
  P -->|Aluguel de veículo| V["Abre Aluguel de Carros com categoria do carro, emissão, reserva e serviços inclusos"]
  V --> VD["Retirada e devolução têm local, data e hora próprios"]
  P -->|Cruzeiro| C["Navio, emissão, início, fim, reserva e destino"]
  C --> CD["Número e tipo da cabine, acomodação, regime e serviços inclusos"]
  P -->|Pacote turístico| T["Nome do Pacote, transporte, emissão, início, fim e reserva"]
  T --> TD["Serviços inclusos aceita vários valores. Subproduto tem busca própria"]
  HD --> F["Viajante e valores do item"]
  VD --> F
  CD --> F
  TD --> F
```

- **Diária de hospedagem.** A busca de **Hotel (Fornecedor de Serviço)** apresenta sugestões. No calendário, entrada em 10/01/2027 e saída em 13/01/2027 produziram **3** no campo desabilitado **Diária(s)**. O seletor de **Acomodação** ofereceu Single, Double, Twin, Triple, Quadruple, Quintuple e Sextuple. As mesmas opções apareceram em Cruzeiro. [Teste das datas](hospedagem.md)
- **Aluguel de veículo.** O rótulo do menu e o título da ficha diferem. A ficha usa **Local retirada**, **Data/Hora retirada**, **Local devolução** e **Data/Hora devolução**. Pode-se registrar locais diferentes.
- **Cruzeiro.** Número e tipo da cabine são campos distintos. Há um campo textual/de busca **Destino** além da escolha Nacional ou Internacional.
- **Pacote turístico.** **Subproduto** abre uma busca dentro da ficha. **Serviços inclusos** tem seleção múltipla, e a ajuda orienta digitar ao menos três letras. Para lançar também uma hospedagem como item independente, usa-se o próximo **Novo item de venda**. O botão **nova venda pacote** no painel inicia outro fluxo, a partir de um pacote cadastrado. [Venda de pacote cadastrado](venda-e-viajantes.md#pacote-cadastrado)

## Ingresso, passeio, seguro, educacional e outros

```mermaid
flowchart TD
  P{"Selecione o item de venda"} -->|Ingresso| I["Ingresso, reserva, emissão e data de utilização"]
  I --> IH{"Não informar o horário?"}
  IH -->|Marcado| ID["Campo de hora continua na tela e fica desabilitado"]
  IH -->|Desmarcado| IE["Campo de hora editável"]
  P -->|Passeio| A["Nome do Passeio, emissão, início, fim, serviços inclusos e reserva"]
  P -->|Seguro viagem| S["Seguro, emissão, início, fim e reserva"]
  P -->|Educacional| E["Escola, tipo do produto educacional, idioma, cidade, país, reserva, emissão, início e fim"]
  P -->|Outros| O["Descrição, tipo do produto, reserva, serviços inclusos, emissão, início e fim"]
  ID --> F["Viajante e valores do item"]
  IE --> F
  A --> F
  S --> F
  E --> F
  O --> F
```

Todos os 12 tipos mostraram **Fornecedor** e a escolha de destino **Nacional / Internacional**. O fornecedor de serviço ganha um rótulo específico em três fichas — **Companhia aérea**, **Hotel** e **Escola**. Trocar de Nacional para Internacional nos 12 produtos manteve os mesmos rótulos de campos visíveis. Em **Educacional**, **Cidade** e **País** já estavam presentes ao abrir a ficha. Em **Diária de hospedagem** e **Cruzeiro**, escolher **Sextuple** em **Acomodação** também manteve os mesmos campos.

## Viajante, contato e valores

```mermaid
flowchart TD
  P["Seção Viajante de um item"] --> Q{"Qual controle?"}
  Q -->|Contato| C{"Como identificar esta pessoa?"}
  C -->|Criar Contato| CN["Nome, sobrenome, documentos, datas e dados de contato"]
  C -->|Alterar para outro Contato já Cadastrado| CE["Aparece Selecione um viajante existente"]
  Q -->|Recebimento| R["Taxas, Tarifas e Valores do Passageiro"]
  R --> RT{"Qual o produto?"}
  RT -->|Passagem aérea| AV["Bilhete, tipo passageiro, assento, bagagem, tarifa e taxa de embarque"]
  AV -->|Marcar Remarcação| RM["Aparecem Número bilhete origem e Taxa Remarcação"]
  AV -->|Trocar a moeda para EURO| MO["Aparece Tarifa (EUR)"]
  RT -->|Rodoviário| RD["Tarifa, categoria do assento e número do bilhete"]
  RT -->|Pacote turístico| PA["Tarifa e Taxa de Embarque"]
  RT -->|Demais produtos| TR["Tarifa, taxas, desconto e reembolso"]
  Q -->|Pagamento ao Fornecedor| PG["Valores do fornecedor, câmbio, desconto, comissão, incentivo e resultado"]
  Q -->|Adicionar Viajante| AD["Novo viajante. Na hospedagem testada, tarifa inicial de R$ 0,00"]
  Q -->|Adicionar Viajante copiando Valores desta Venda| CP["Novo viajante. Na hospedagem testada, copiou a tarifa de R$ 125,00"]
  Q -->|Remover Viajante| EX{"Confirmar remoção?"}
  EX -->|OK| X["Quantidade de viajantes diminui"]
  EX -->|Cancelar| K["Quantidade se mantém"]
```

Os dois painéis de valores foram abertos nos 12 produtos. No aéreo, **Recebimento** também mostra RAV, DU e campos de reembolso. Mudar a moeda do recebimento de REAL para EURO fez aparecer **Tarifa (EUR)**. Selecionar **CHD** em **Tipo Passageiro** manteve os mesmos rótulos visíveis. Em **Pagamento ao Fornecedor** aparecem a moeda do fornecedor, a comissão do consultor e a ação **Aplicar comissão padrão do consultor**. A interface avisa sobre bloqueio de alterações quando há título criado.

Na hospedagem, preenchi **Tarifa (BRL)** com **125,00** no recebimento do primeiro viajante. **Adicionar Viajante copiando Valores desta Venda** abriu o segundo com **125,00**. Em seguida, **Adicionar Viajante** abriu o terceiro com **0,00**. Essa comparação verificou a tarifa de recebimento. Outros valores de cópia, inclusive comissão e taxas, permanecem em aberto.

Com dois viajantes, cancelar a confirmação de remoção manteve o segundo e confirmar o retirou. Com um só viajante na hospedagem, **Remover Viajante** ficou oculto. Em **Contato → Criar Contato**, a tela exibe nome, sobrenome, sexo, aniversário, idade, CPF, RG, nacionalidade, estado civil, passaporte, vencimento, e-mail e telefone. A busca de contato cadastrado foi aberta sem vincular um cliente real.

## Textos, regras, anexos e saída do rascunho

```mermaid
flowchart TD
  R["Depois do último item"] --> Q{"Qual seção ou comando?"}
  Q -->|Observações| O["Abre uma área de texto da venda"]
  Q -->|Condições gerais| C["Abre o texto usado na Confirmação de Reserva, segundo a ajuda"]
  Q -->|Regras| S["Abre uma linha com busca de regra"]
  S -->|Adicionar| A["Aparece outra linha de regra"]
  A -->|Remover| S
  Q -->|Anexo| F["Adicionar anexo abre o seletor de arquivo"]
  Q -->|Voltar| V{"Sair e perder as alterações não salvas?"}
  V -->|CANCELAR| K["Continua na edição com o produto selecionado"]
  V -->|OK| P["Retorna ao painel Vendas"]
  Q -->|Salvar venda| T["Abre o aviso de fechamento"]
```

O item tem **Descrição dos serviços** e **Observações** próprios. No rodapé há outra seção **Observações**, válida para a venda. Em **Regras**, adicionar levou de uma para duas linhas de busca e remover a segunda voltou a uma. Em **Anexo**, o controle encontrado é um campo de arquivo. Nenhum arquivo foi enviado. Em **Voltar**, as duas respostas foram exercitadas com um item de teste no rascunho.

## Conferência, fechamento e validações

```mermaid
flowchart TD
  C["Conferir Total Bruto, Total líquido, Taxas e Resultado Total"] --> S["Salvar venda"]
  S --> Q{"Aviso de fechamento. Deseja continuar?"}
  Q -->|CANCELAR| B["Voltar à edição"]
  Q -->|OK| V{"Casos exercitados com a rede bloqueada"}
  V -->|Sem item| N["Mensagem solicitando ao menos um item"]
  V -->|Aéreo com itinerário incompleto| A["Mensagem para preencher os trechos ou excluir os incompletos"]
  V -->|Hospedagem incompleta| H["Aviso de indisponibilidade no teste offline"]
  V -.->|Dados válidos e conexão ativa| E["Resultado do servidor, número da venda e efeitos financeiros a verificar"]
```

**Salvar venda** apresentou o aviso “Salvar esta venda resultará no seu fechamento. Deseja continuar?” nos três ensaios. Ao confirmar sem item, a interface pediu ao menos um. No aéreo, pediu para preencher todos os campos dos itinerários inseridos ou excluir os trechos incompletos. Na hospedagem incompleta, apareceu o aviso de indisponibilidade na sessão sem rede. Esse último resultado deixa em aberto qual mensagem o servidor daria com a conexão ativa.

### Campos sinalizados como obrigatórios no formulário

Leitura dos controles visíveis e editáveis marcados como obrigatórios no navegador, com **Criar Contato** aberto e o item recém-selecionado. Nos 12 tipos apareceram **Consultor**, **Selecione o item de venda**, **Fornecedor**, **Nome** e **Sobrenome**. A tabela acrescenta os campos específicos de cada ficha. Regras de envio podem depender de dados e cadastros escolhidos.

| Produto | Controles adicionais sinalizados no rascunho |
| --- | --- |
| Passagem aérea | Companhia aérea, Localizador, Data de Emissão, Origem, Destino, Saída, Chegada e Voo do itinerário |
| Diária de hospedagem | Hotel, Emissão, Check-in, Check-out, Reserva, Categoria e Regime |
| Outros | Descrição, Tipo do Produto, Reserva, Emissão, Início e Fim |
| Pacote turístico | Nome do Pacote, Emissão, Início, Fim e Reserva |
| Seguro viagem | Seguro, Emissão, Início, Fim e Reserva |
| Aluguel de veículo | Categoria do carro, Emissão, Reserva, locais e datas/horas de retirada e devolução |
| Rodoviário | Reserva, Data de Emissão, Companhia, Classe, Origem, Destino, Saída e Chegada do itinerário |
| Trem | Reserva, Data de Emissão, Companhia, Classe, Origem, Destino, Saída e Chegada do itinerário |
| Cruzeiro | Navio, Emissão, Início, Fim, Reserva, Número da cabine, Tipo da cabine, Regime e Destino |
| Passeio | Nome do Passeio, Emissão, Início, Fim e Reserva |
| Ingresso | Ingresso, Reserva, Emissão e Data de utilização |
| Educacional | Tipo do produto educacional, Idioma, Reserva, Emissão, Início e Fim |

## Alcance da verificação

Inspeção da **criação manual** na interface da agência em 07/12/2026. Cada tipo foi aberto individualmente. Os ciclos dos diagramas representam a repetição de itens, trechos ou viajantes e permitem seguir combinações como hospedagem + duas passagens na mesma venda. A resposta ao fechamento foi exercitada em sessões isoladas, com a rede bloqueada antes da confirmação. Nenhuma venda de teste foi gravada.

Continuam sem confirmação a associação efetiva a um orçamento ou contato da agência, a criação de dados auxiliares pelo autocomplete, o envio de anexos e o resultado de uma primeira gravação válida no servidor. A numeração, a persistência após reabrir, a liberação de documentos e a geração de títulos dependem dessa última etapa. O fluxo praticado pela Gil fora do PaxPro é uma questão separada.
