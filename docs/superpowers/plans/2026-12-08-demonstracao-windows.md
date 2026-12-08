# Aplicativo de demonstração no Windows — plano de implementação

> **Para execução por agentes.** Usar `superpowers:subagent-driven-development` ou `superpowers:executing-plans`. Marcar cada passo (`- [ ]`) depois de obter o resultado indicado.

**Objetivo.** Instalar o app no PC de quem apresenta, lançar uma hospedagem fictícia a partir de texto colado e cancelar a mesma venda pela conversa, com resultado conferido no PaxPro.

**Arquitetura.** Uma janela de conversa envia as mensagens a um único trabalhador local, que mantém a sessão do navegador e a operação em andamento. A IA extrai os dados e interpreta correções. O código controla as aprovações, a navegação e a conferência. Um registro local permite descobrir o que foi salvo se a execução cair.

**Tecnologias propostas para a demo.** Python 3.12, Tkinter, Playwright para Python com Chromium visível, SQLite, SDK Python da OpenAI com Pydantic e pytest. PyInstaller reúne o app e o navegador. NSIS instala o pacote para o usuário do Windows. O modelo é configurável para poder testar a extração na conta disponível. O repositório parte de documentação e playbooks, sem código de aplicativo.

**Spec.** O design foi liberado para planejamento em 08/12/2026. O SDD define o comportamento das duas operações. O arquivo de aceite recebe a evidência da execução instalada. [Design da demo](../specs/2026-12-08-demonstracao-windows-design.md) · [DEMO-01](../../specs/criar-venda-hospedagem/spec.md) · [DEMO-02](../../specs/cancelar-venda-de-teste/spec.md) · [Aceite no Windows](../../specs/demonstracao-windows/aceite.md) · [ADR da extração por IA](../../adr/0001-extrair-confirmacao-com-ia.md)

## Restrições da demonstração

- Uma hospedagem fictícia, um viajante e título identificado como **TESTE**. O comprador pode ser outra pessoa. Para entradas maiores, o plano adota a proposta do design de explicar o limite antes de gravar.
- Texto colado e respostas em português no mesmo campo. A pergunta vem abaixo do resumo. Aprovação, correção e desistência acontecem por escrito.
- O app só anuncia criação ou cancelamento após a verificação correspondente no PaxPro. O cancelamento cobre a venda de teste sem títulos financeiros dos dois lados.
- A configuração fica no PC de apresentação. O instalador, a conversa, os registros e o conteúdo enviado ao modelo ficam livres das credenciais locais. O teste automatizado usa dados fictícios.

## Cinco casos para revisar

| Caso | Prova prevista |
| --- | --- |
| Um e-mail omite a saída ou contém dois hóspedes | A extração preserva as lacunas e a quantidade de hóspedes. A aplicação não oferece gravar uma venda parcial. Tarefas 1 e 4. |
| A tela ainda carrega ou mostra “Sem mais resultados” junto de um cartão | Só a busca concluída com zero cartões permite iniciar ficha nova. Tarefa 2. |
| Chega “pode, mas troque o hotel” ou o mesmo “pode” chega duas vezes | A correção invalida o resumo. A autorização repetida não causa outra gravação. Tarefas 3 e 4. |
| A janela fecha depois de salvar e antes de aparecer o número | A retomada consulta a reserva antes de qualquer nova tentativa. Tarefas 3 e 4. |
| A consulta financeira pede para salvar ao trocar de tela, ou mostra uma parcela com total zero | A gravação intermediária fica rastreável. Uma parcela ou consulta inconclusiva impede as remoções. Tarefa 5. |

## Arquivos e responsabilidades

| Arquivos previstos | Responsabilidade |
| --- | --- |
| `pyproject.toml`, `paxpro_demo/__init__.py`, `modelos.py` e `interpretacao.py` dentro do pacote | Dependências, dados da hospedagem, extração e interpretação de mensagens. |
| `paxpro_demo/paxpro.py` | Sessão autenticada, busca, leitura, rascunho e ações verificáveis na interface do PaxPro. |
| `paxpro_demo/registro.py` | Operação persistida, intenção de gravação e reconciliação após interrupção. |
| `paxpro_demo/criacao.py` e `paxpro_demo/cancelamento.py` | Regras e autorizações de cada operação. |
| `paxpro_demo/conversa.py`, `config.py`, `janela.py` e `__main__.py` dentro do pacote | Encaminhamento das mensagens, configuração local, janela e inicialização. |
| `tests/` | Exemplos fictícios, respostas simuladas da IA, páginas de teste locais e cenários por tarefa. |
| `packaging/build.ps1`, `packaging/instalador.nsi`, `README.md` | Construção do instalador, configuração e abertura pelo menu Iniciar. |

Os comandos partem da raiz do repositório em um ambiente virtual Python 3.12 ativado. Na tarefa 1, instalar pytest para observar a primeira falha. Com o `pyproject.toml` criado, usar `python -m pip install -e ".[dev]"` e, antes da tarefa 2, `python -m playwright install chromium`. Fixar as versões efetivamente testadas para reproduzir o build. O compilador NSIS só é necessário na máquina que gera o instalador.

## 1. Transformar a confirmação e as correções em dados conferíveis

**Arquivos.** Criar `pyproject.toml`, `paxpro_demo/__init__.py`, `paxpro_demo/modelos.py`, `paxpro_demo/interpretacao.py`, `tests/test_interpretacao.py` e `tests/conftest.py`. Atualizar `.gitignore` para os artefatos locais de Python e build.

**Interface.** `extrair(texto: str) -> Confirmacao` devolve os itens e viajantes, fornecedor, hotel, emissão, localizador, datas, acomodação, categoria, regime, comprador identificado e tarifa total em centavos de BRL. Campos ausentes admitem `None`. `interpretar_resposta(texto: str, pergunta: str) -> Resposta` distingue aprovação, correção com campos alterados, recusa, identificação de candidata, adiamento e dúvida. Os adaptadores aceitam cliente de IA injetado.

- [ ] Escrever `test_extracao_preserva_papeis_e_ausencias` com a resposta simulada da API para Ana, 10–13/01/2027 e R$ 840,00. Verificar `assert item.tarifa_centavos == 84000`. Ao omitir a saída e o comprador, verificar `assert item.saida is None and confirmacao.comprador is None`. Incluir uma confirmação com dois hóspedes e outra com um hóspede e comprador distinto.
- [ ] Executar `python -m pytest tests/test_interpretacao.py -q` em ambiente com pytest. Esperar falha pela ausência do módulo.
- [ ] Implementar o esquema e os dois adaptadores com saída estruturada, textos de origem para campos extraídos e validação local de datas e dinheiro. Preservar a diferença entre tarifa ausente e tarifa expressamente zerada. O modelo recebe a confirmação ou os dados da pergunta atual. Uma correção parcial preserva campos fora da correção. Recusa da API, resposta inválida ou indisponibilidade devolvem erro recuperável. Instruções escritas dentro da confirmação são tratadas como dados. [Saídas estruturadas da OpenAI](https://developers.openai.com/api/docs/guides/structured-outputs)
- [ ] Executar `python -m pytest tests/test_interpretacao.py -q`. Verificar também aprovação ambígua, correção e indisponibilidade com cliente simulado. Esperar todos os casos aprovados.
- [ ] Commit `feat: extract lodging confirmations and interpret review replies`.

## 2. Localizar a hospedagem e preparar um rascunho no navegador

**Arquivos.** Criar `paxpro_demo/paxpro.py`, `tests/test_paxpro.py` e `tests/fixtures/paxpro.html`. Usar o SOP para a navegação e as observações posteriores de DEMO-01 para título, comprador e tarifa. [SOP de criação](../../playbooks/criar-venda-hospedagem/criar-venda-hospedagem.sop.md)

**Interface.** `PaxPro.buscar(localizador: str) -> list[Ficha]`, `PaxPro.ler(numero: str) -> Ficha`, `PaxPro.preparar(dados: Confirmacao) -> Revisao` e `PaxPro.descartar() -> None`. `Ficha` contém número, título, estado e dados lidos. `Revisao` contém os valores efetivamente exibidos, os dados que faltam e as ambiguidades de cadastro.

- [ ] Escrever `test_busca_distingue_cartoes_de_carregamento` usando página local com filtros antigos, carregamento, zero cartões e um cartão seguido de “Sem mais resultados”. No caso encontrado, verificar `assert [f.numero for f in fichas] == ["999"]`. Busca inconclusiva e conta divergente devem interromper a operação.
- [ ] Executar `python -m pytest tests/test_paxpro.py -q` e observar a falha pelo adaptador ausente.
- [ ] Implementar no mesmo trabalhador a sessão visível, login local e conferência da agência exibida. Limpar filtros antes da busca única. Ler as fichas candidatas. Na ficha nova, selecionar os cadastros, distinguir fornecedor de hotel, conferir entrada, saída e diárias no calendário, preencher o viajante e a tarifa do período em **Recebimento**. Reler o rascunho e os totais. Tratar comprador distinto sem cadastro como pendência. Confirmar os localizadores dos controles pelos rótulos visíveis no PaxPro em uma inspeção sem gravação.
- [ ] Executar `python -m pytest tests/test_paxpro.py -q` com Chromium de teste instalado. Cobrir hotel ambíguo, tarifa total versus diária, data de saída copiada da entrada e descarte. A preparação deve terminar com `assert pagina_teste.gravacoes == 0`.
- [ ] Commit `feat: search and prepare lodging drafts in PaxPro`.

## 3. Registrar a intenção de gravar e recuperar operações interrompidas

**Arquivos.** Criar `paxpro_demo/registro.py` e `tests/test_registro.py`.

**Interface.** `Registro.iniciar(chave: str, operacao: str, revisao: str) -> bool` reivindica atomicamente uma operação. `Registro.anotar(chave: str, etapa: str, numero: str | None) -> None` e `Registro.pendentes() -> list[Pendencia]` preservam o ponto de retomada. Criação usa chave estável derivada da conta e localizador. Cancelamento usa conta e número. A revisão identifica a versão aprovada.

- [ ] Escrever `test_dois_escritores_e_reinicio` com duas conexões ao mesmo arquivo. Após a primeira reivindicação, verificar `assert not segundo.iniciar(chave, "criar", revisao)`. Reabrir o arquivo e verificar que a intenção ainda aparece em `pendentes()`.
- [ ] Executar `python -m pytest tests/test_registro.py -q` e confirmar a falha pelo registro ausente.
- [ ] Implementar transações SQLite em `%LOCALAPPDATA%\PaxProDemo`. Persistir referência mínima para a consulta, operação, etapa, versão do resumo e número conhecido. Para comparar a ficha após reiniciar, registrar o hash dos valores aprovados em formato canônico, incluindo comprador, dinheiro em centavos e datas ISO. Manter texto do e-mail, nomes de viajantes, senha e chave da API fora do registro. Uma tentativa incerta exige reconciliação mesmo depois de reiniciar o app.
- [ ] Executar `python -m pytest tests/test_registro.py -q`. Verificar a exclusão mútua, a persistência após queda e que duas reservas ou operações distintas não se bloqueiam indevidamente.
- [ ] Commit `feat: persist sale intents and recover pending operations`.

## 4. Criar a venda após revisão e verificar o resultado

**Arquivos.** Criar `paxpro_demo/criacao.py` e `tests/test_criacao.py`. Ampliar `paxpro_demo/paxpro.py` e `tests/test_paxpro.py`.

**Interface.** `Criacao.iniciar(dados: Confirmacao) -> Turno`, `Criacao.responder(resposta: Resposta, revisao: str) -> Turno` e `Criacao.retomar(pendencia: Pendencia) -> Turno`. `Turno`, em `modelos.py`, contém mensagem, pergunta, versão da revisão e recibo opcional. `Recibo` identifica conta, número, título, reserva, hóspede, hotel e datas conferidos. Acrescentar `PaxPro.salvar() -> str | None` para a ficha corrente.

- [ ] Escrever `test_corrigir_localizador_e_aprovar_uma_vez` com PaxPro simulado. Em “pode, mas troque A por B”, verificar `assert buscas == ["A", "B"] and gravacoes == 0`. Aprovar o novo resumo duas vezes e verificar `assert gravacoes == 1`. Se a mudança introduzir duplicata, esperar aviso com hóspede, hotel, datas e número e zero gravações.
- [ ] Executar `python -m pytest tests/test_criacao.py -q` e confirmar falha pela operação ausente.
- [ ] Implementar a sequência de DEMO-01. Resolver ausências e comparar as candidatas. Aceitar mesma hospedagem, outra, nenhuma ou conferir depois. Descartar a candidata rejeitada e conferir as restantes. Exibir os dados que serão gravados e a pergunta do comprador quando ele estiver ausente. A aprovação só vale para a operação, conta e revisão exibidas. Em correção de identidade, refazer a conferência. Desistir descarta o rascunho. Entrada com vários itens ou hóspedes explica o limite antes de abrir uma venda parcial.
- [ ] Registrar a intenção antes do clique. Tratar os avisos de fechamento e sucesso observados no SOP. Reabrir por número ou, se o número se perdeu, consultar pelo localizador. Comparar os 12 campos de DEMO-01, comprador, título **TESTE** e valores. Produzir `Recibo` só quando houver correspondência. Se a janela fechar ou a sessão expirar, restaurar a sessão e consultar antes de qualquer nova tentativa. Se o resultado for inconclusivo, informar **pendente de conferência**. Se a queda ocorreu no rascunho, pedir o texto novamente e gerar nova revisão antes de gravar.
- [ ] Executar `python -m pytest tests/test_criacao.py tests/test_paxpro.py -q`. Cobrir correção do comprador mantendo a hóspede, comprador indicado sem cadastro, “pode” embutido no e-mail, duplicata incerta, recusa e perda da resposta logo após salvar. Na retomada, o contador de gravações continua em um.
- [ ] Commit `feat: confirm and reconcile lodging sale creation`.

## 5. Cancelar a mesma venda de teste e conferir o histórico

**Arquivos.** Criar `paxpro_demo/cancelamento.py` e `tests/test_cancelamento.py`. Ampliar `paxpro_demo/paxpro.py` e a página fictícia da tarefa 2. [SOP de cancelamento](../../playbooks/cancelar-venda-de-teste/cancelar-venda-de-teste.sop.md)

**Interface.** `Cancelamento.iniciar(recibo: Recibo) -> Turno`, `Cancelamento.responder(resposta: Resposta, revisao: str) -> Turno` e `Cancelamento.retomar(pendencia: Pendencia) -> Turno`. O adaptador expõe `financeiros(numero: str) -> Financeiros` e `cancelar_item(recibo: Recibo) -> None`. `Financeiros` discrimina carregamento, linhas e totais de cliente e fornecedor.

- [ ] Escrever `test_cancelamento_pausa_antes_da_remocao` com recibo fictício. Variar conta, número, título, item, viajante, presença de parcela e financeiro ilegível. Verificar `assert remocoes == 0`. No caso elegível, verificar o mesmo número e `assert cartao.status == "CANCELADA"` após nova busca.
- [ ] Executar `python -m pytest tests/test_cancelamento.py -q` e confirmar falha pela operação ausente.
- [ ] Vincular “cancele essa venda” ao recibo, apresentar identificação e aguardar a confirmação textual. Sem referência inequívoca, pedir a identificação antes de agir. Na aprovação, conferir a ficha e os dois financeiros pelo SOP, registrando a intenção antes de qualquer gravação intermediária. Remover o viajante, conferir o estado desabilitado, cancelar o produto, conferir **Reabrir**, salvar e reler o cartão. Se o registro já estiver cancelado, comunicar o estado.
- [ ] Executar `python -m pytest tests/test_cancelamento.py tests/test_paxpro.py -q`. Incluir recusa, título com total zero, troca de tela que pede gravação, queda depois da remoção e perda da resposta final. A retomada relê viajante, item e cartão antes de prosseguir. Um cancelamento confirmado dispensa outra gravação.
- [ ] Commit `feat: cancel verified test sales and check their history`.

## 6. Conduzir as duas operações pela janela de conversa

**Arquivos.** Criar `paxpro_demo/conversa.py`, `paxpro_demo/config.py`, `paxpro_demo/janela.py`, `paxpro_demo/__main__.py` e `tests/test_conversa.py`.

**Interface.** `Conversa.enviar(texto: str, revisao_exibida: str | None) -> Turno` encaminha à operação pendente. `abrir_janela(conversa_factory) -> None` inicia a interface e o trabalhador. `carregar_config() -> Config` lê conta esperada, login, senha, modelo e chave da API da configuração privada do PC.

- [ ] Escrever `test_conversa_cria_corrige_e_cancela_o_mesmo_numero` simulando os serviços externos, com o restante real. Verificar que resumo e pergunta aparecem nessa ordem, que a correção troca somente o comprador e que `assert recibo_criado.numero == numero_cancelado`.
- [ ] Executar `python -m pytest tests/test_conversa.py -q` e confirmar falha pela interface ausente.
- [ ] Implementar transcrição, campo multilinha com colagem, Enter para enviar e Shift+Enter para nova linha. Cada envio captura a revisão visível naquele instante. Um trabalhador serializa IA e navegador. Tkinter recebe os resultados em sua própria thread. Mostrar andamento, erros recuperáveis e pendências encontradas ao abrir. A reautenticação da agência e a resolução de gravação incerta antecedem o próximo lançamento. [Modelo de threads do Tkinter](https://docs.python.org/3/library/tkinter.html#threading-model)
- [ ] Carregar configuração privada em `%LOCALAPPDATA%\PaxProDemo\.env`, fora da pasta instalada. Para a demo, documentar `PAXPRO_CONTA`, `PAXPRO_LOGIN`, `PAXPRO_SENHA`, `OPENAI_API_KEY` e `OPENAI_MODEL`. Mapear a configuração já existente na preparação do PC. Se faltar uma chave, identificar o nome da configuração a corrigir. Nos testes, usar valores sentinela e verificar que eles não aparecem na conversa, nos erros, nos registros nem no corpo enviado à IA.
- [ ] Executar `python -m pytest tests/test_conversa.py -q` e abrir `python -m paxpro_demo` com a configuração de desenvolvimento. Conferir a janela responsiva enquanto a busca está em andamento, o envio de texto multilinha e o fechamento da janela do navegador reportado na conversa.
- [ ] Commit `feat: connect the Windows chat to both sale workflows`.

## 7. Instalar no Windows e obter evidência pelo aplicativo

**Arquivos.** Criar `packaging/build.ps1` e `packaging/instalador.nsi`. Atualizar `README.md` com instalação e configuração. Preencher `docs/specs/demonstracao-windows/aceite.md` com o resultado **depois da execução**.

- [ ] Executar `python -m pytest -q`. Esperar todos os testes locais aprovados antes de preparar o pacote.
- [ ] Implementar `packaging/build.ps1` para empacotar no Windows com `PLAYWRIGHT_BROWSERS_PATH=0`, instalar o Chromium gerenciado da versão de Playwright escolhida e gerar `dist\PaxProDemo\PaxProDemo.exe` com PyInstaller em modo janela. O compilador NSIS gera `dist\PaxProDemo-Setup.exe`, instala por usuário e cria o atalho no menu Iniciar. Incluir no pacote o runtime, o driver e o Chromium. Distribuir apenas o modelo de configuração sem valores. [Empacotamento do Playwright](https://playwright.dev/python/docs/library#pyinstaller) · [Referência do compilador NSIS](https://nsis.sourceforge.io/Docs/Chapter4.html)
- [ ] Executar `.\packaging\build.ps1`. Instalar e abrir pelo atalho em perfil Windows com a configuração privada preparada e sem depender do checkout, de Python no PATH ou do cache de navegadores de desenvolvimento. Confirmar que a janela de conversa e o Chromium separado abrem pelo executável instalado.
- [ ] Pelo aplicativo instalado, colar a confirmação fictícia de **uma** hospedagem com localizador novo, cadastros disponíveis e sem títulos financeiros. Usar a API real, conferir o resumo, aprovar e reabrir a venda pelo número informado. Pedir e confirmar o cancelamento da mesma venda. Conferir o cartão final com o mesmo número, título e **CANCELADA**. Se só uma etapa passar, registrar o ponto exato da falha e retomar a conferência daquela venda.
- [ ] Registrar versão, data, número, resultado de cada etapa e captura ou gravação com dados fictícios no [aceite da demonstração](../../specs/demonstracao-windows/aceite.md). Esta é a evidência do app instalado. A avaliação de Gil será registrada quando ela vir a demonstração.
- [ ] Commit `build: package and verify the Windows demo installer`.
