# ADR 0001 — Extrair os campos da confirmação com IA

**Estado:** aceito por Guilherme em 04/12/2026 para a demonstração. Implementação e validação com Gil pendentes.

## Contexto

Gil quer aproveitar os dados de uma confirmação de hospedagem para preencher uma venda existente. Na reunião, Guilherme descreveu a leitura do texto, o preenchimento dos campos e a revisão pela usuária. O formato usado pelo fornecedor ainda precisa ser observado. [Reunião, 13:57–15:17 e 17:11–17:30](../context/perguntas-e-resultados.md#o-que-já-sabemos)

## Alternativas consideradas

A extração por regras locais permite reconhecer rótulos de um formato conhecido sem custo de inferência. Mudanças nos rótulos podem exigir ajustes. Um modelo de IA pode interpretar variações de redação, mas também pode extrair um valor incorreto. A qualidade com as confirmações da agência ainda precisa ser medida.

## Decisão

Na conversa de 04/12, Guilherme escolheu usar IA na leitura da confirmação. O modelo recebe o texto necessário e devolve os campos previstos em H01, sinalizando ausências. A automação usa o número da venda informado por Gil para localizar o registro em H02. Gil revisa os valores e decide o que salvar em H03. A escolha do modelo específico permanece aberta. [Requisitos e cenários da demo](../specs/hospedagem-paxpro.md)

## Consequências

Podemos testar a extração com texto fictício antes de integrar o navegador. Um resultado correto nesse teste ainda exige confirmação com um exemplo do fornecedor. O uso de um serviço de IA por API introduz custo por chamada e exige definir quais dados da confirmação serão enviados. A responsabilidade de localizar a venda e a decisão de salvar continuam explícitas, inclusive quando o modelo devolve campos incompletos.
