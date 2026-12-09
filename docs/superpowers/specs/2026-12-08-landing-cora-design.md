# Landing da Cora Confere

Guiler aprovou em 08/12/2026 o desenho da abertura e da passagem para a demonstração. A página apresenta uma agente de IA ao dono e à equipe de uma agência de viagens. O objetivo da primeira versão é receber pedidos de demonstração.

## Percurso aprovado

Consideramos abrir a página com as oportunidades comerciais do dono ou mostrar a Cora em ação logo depois de apresentá-la. Guiler escolheu a segunda abordagem. Ela permite ao visitante entender o que significa delegar uma tarefa antes de imaginar onde usaria o tempo disponível. A pesquisa de mercado poderá refinar a mensagem comercial.

O filme contínuo da cabine abre a página. A rolagem conduz o visitante por três momentos. As frases abaixo são propostas de redação para esse desenho.

| Cena | Conteúdo |
| --- | --- |
| Dentro da cabine | Marca pequena e um título curto que identifique a Cora como agente de IA para agências de viagens. |
| Saída pela janela | Uma legenda breve acompanha a aproximação. A travessia dá espaço ao filme. Quando o avião aparece por fora, surge a pergunta “E se sobrasse tempo?”. |
| Avião ao longe | “Qual cliente você visitaria?” aproxima o tempo disponível de uma decisão do dono. No desktop, “Veja uma tarefa nas mãos da Cora” conduz à conversa. No celular, o título deve fazer sentido por si. |

A conversa vem imediatamente depois do filme. Um exemplo fictício mostra uma tarefa delegada, uma decisão que a Cora devolve à equipe e um resultado reconhecível após a aprovação. No piloto, a equipe identifica o comprador de uma hospedagem e confere a venda no PaxPro. A categoria da página continua sendo agente de IA para agências de viagens. Mais autonomia e atuação em outros CRMs fazem parte da visão de evolução.

### Conversa de exemplo

A seção começa com o título “Uma tarefa nas mãos da Cora.” A interação da landing é uma simulação local. Nenhum clique nessa conversa deve gravar uma venda.

O compositor traz uma resposta editável da equipe e os contatos da reserva. O visitante pode incluir anexos locais, conferir as etapas que a Cora executa e corrigir o comprador antes de aprovar. Os detalhes de cada etapa concluída podem ser abertos na conversa.

| Momento | O que o visitante vê ou faz |
| --- | --- |
| Delegação | A equipe pede à Cora que prepare uma reserva para Ana Souza, no Hotel Aurora, de 10 a 13 de janeiro, no total de R$ 840. |
| Dúvida | Cora reconhece Ana como hóspede e pergunta quem comprou a hospedagem. |
| Revisão | Ao selecionar “Responder como equipe”, aparece a resposta “Paulo Souza comprou. Ana é a hóspede.” Cora mostra o resumo corrigido e pergunta “Posso lançar assim?”. |
| Resultado | Ao selecionar “Aprovar lançamento fictício”, o visitante vê o número ilustrativo da venda e a identificação de Paulo como comprador e Ana como hóspede. Pode rever a conversa. |

O benefício comercial segue como hipótese: o tempo dedicado à operação poderia ser usado para prospectar, desenvolver uma parceria ou tirar um projeto do papel. A pesquisa de mercado vai orientar qual dessas oportunidades merece mais destaque. Eventuais números de economia de tempo ou de receita dependerão de medições próprias.

## Componentes e continuidade

O Camafeu alado (proposta 60) é a marca aprovada. O filme usa apenas as letras da assinatura “Cora Confere”. O medalhão identifica a Cora na conversa e na aba do navegador. A assinatura completa aparece no rodapé.

Usar Next.js, React, TypeScript, Tailwind CSS e a estrutura do shadcn/ui. A Acai Travel é referência de composição, linguagem e ordem das seções. Os dois componentes escolhidos estão em [docs/prompt/components](../../prompt/components).

A galeria entra depois da conversa e segue a [demonstração do autor](https://21st.dev/@dhxwhy/components/airplane-window-gallery). Exibir duas janelas com assentos, destinos e países, alternando as oito fotografias aéreas da referência em alta resolução. A entrada da seção inicia o passeio: levantar persianas, trocar a paisagem, ampliar e voltar à cabine. O visitante pode abrir uma janela e voltar ao assento por toque ou clique na paisagem ou pela tecla Escape. Com movimento reduzido, a escolha da paisagem fica com o visitante. O CTA da conversa permanece acessível antes da galeria.

O botão [Solicitar demonstração](https://wa.me/5511970349947?text=Oi%2C%20Guiler!%20Gostaria%20de%20agendar%20uma%20demonstra%C3%A7%C3%A3o%20da%20Cora%20para%20minha%20ag%C3%AAncia%20de%20viagens.) acompanha a conversa e pode ser acionado em qualquer etapa dela. O WhatsApp abre no número +55 11 97034-9947 com a mensagem abaixo. O visitante pode editá-la e decide quando enviar.

> Oi, Guiler! Gostaria de agendar uma demonstração da Cora para minha agência de viagens.

Encerrar a página com o crédito [Desenvolvido por Guiler](https://guiler.vercel.app/). O construtor pode ajustar quebras de linha, espaçamento e duração de leitura conforme a tela, preservando a progressão das cenas e a alternativa de movimento reduzido do componente.

## Critérios de revisão

- Na primeira tela, o visitante consegue identificar o produto e seu público.
- Cada frase cabe em sua cena no desktop e no celular e é legível sobre o filme.
- Ao terminar a rolagem do hero, chega-se diretamente à conversa. O exemplo identifica os dados como fictícios e torna visível a aprovação da equipe.
- Com movimento reduzido, os quadros estáticos de abertura e encerramento conduzem à mesma conversa. Em celular, conferir se o título final funciona mesmo quando a nota de apoio está oculta.
- É possível percorrer a conversa e alcançar o CTA pelo teclado. Conferir o número de WhatsApp e a mensagem pré-preenchida no celular e no desktop.
- O rodapé encerra a página com o crédito “Desenvolvido por Guiler” apontando para o portfólio.
