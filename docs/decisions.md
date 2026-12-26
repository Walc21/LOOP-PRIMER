# Decisões arquiteturais

## ADR-046 — Minimização de dados nos verificadores e na Central

**Status:** Aceito. **Data:** 2026-11-18.

O ADR-023 passa a exigir que os verificadores externos do M7 sejam resolvidos
por entradas absolutas de `PATH` fora da árvore do candidato. O pdflatex
executa com shell escape desabilitado e as políticas restritivas de leitura e
escrita do TeX Live. Os subprocessos recebem um ambiente mínimo e a leitura
de sua saída tem limite de tamanho e tempo. O relatório guarda o resultado
do verificador sem copiar sua saída. O gate de referências usa o diagnóstico
do compilador em memória. A leitura de relatórios históricos continua regida
pelo contrato de integridade do M7.

No ADR-037, o Origin de um POST deve corresponder ao Host loopback exato.
O ledger mantém o campo `idempotency_key` como identificador de correlação
e grava seu SHA-256 em novos registros. A projeção pública omite o campo,
inclusive em eventos anteriores. Os diffs de configuração redigem a subárvore
sensível inteira, incluindo na leitura de rascunhos e respostas em cache
anteriores. Os registros duráveis existentes são preservados.
Leituras de rascunhos, idempotência e a abertura do lock de auditoria
rejeitam caminhos simbólicos sob `state/control-center/`.

Os backends de inferência do ADR-032 repetem a validação canônica da URL
antes de acessar credenciais ou despachar. Respostas HTTP de erro são
fechadas sem consumir o corpo. Valores inválidos para o motivo de término
são tratados como falha estruturada após despacho.

O repositório encaminha relatos pelo canal privado do GitHub e mantém a
atribuição do titular na licença. Credenciais e estado local entram nas
exclusões do Git. A publicação SARIF segue a regra de SHA fixo do ADR-045.

## ADR-045 — Permissões mínimas e análise estática na CI

**Status:** Proposto para validação em PR. **Data:** 2026-09-27.

O Scorecard publicado para `bdcc873` registrou permissões implícitas na CI,
referências móveis de ações e ausência de SAST e atualizações automáticas.
Workflows de teste usam `permissions: read-all` e checkout sem persistir
credenciais. Ações são fixadas por SHA de tag conferida; Dependabot propõe
atualizações semanais, sujeitas a revisão e à CI. CodeQL examina Python em
push e pull request, com `security-events: write` restrito ao job
de análise. O workflow Scorecard preserva a permissão específica para publicar
seu SARIF e resultado autenticado. Os alertas gerados por essas ferramentas
exigem triagem por evidência; pontuação agregada não comprova vulnerabilidade
nem correção de código. Nenhum passo executa Prime, modelo ou ciclo científico.
O JavaScript da UI em `.prime` não foi descoberto pelo CodeQL nesta configuração;
a análise de JavaScript exige revisão separada, sem job vermelho permanente.
O lock `requirements-ci.txt` contém versões e hashes do conjunto completo de
dependências da CI. A instalação exige hashes e não atualiza pip por comando
solto. Alterações no lock exigem regeneração, revisão e validação da matriz.

## ADR-044 — Equipe efêmera de manutenção e runtime Python canônico

**Status:** Aceito; implementação em andamento. **Data:** 2026-09-18.

A manutenção de código passa a ter uma topologia operacional própria, separada
dos 21 papéis científicos e de `PrimeRLMAdapter`. A sessão raiz atua como
`maint-coordinator`; cada rodada admite no máximo um `maint-implementer`, único
escritor nos paths explicitamente permitidos, e depois um
`maint-verifier` novo e somente leitura. Filhos são efêmeros, folhas e
recriados por tarefa. O handoff fecha versão, tarefa, papel, fase, estado
`PASS|BLOCKED|UNCERTAIN`, arquivos, comandos com exit codes, riscos e próximo
passo, sem cadeia de raciocínio ou segredo.

A estrutura durável é documentação e skill Markdown project-local. Não serão
criados roster, daemon, `.prime/agent/agents/`, `team.yaml`, configuração global
ou estado canônico paralelo. A execução usa somente as superfícies confirmadas
no Prime Agent local: `rlm.spawn`, handle de admissão,
`rlm.list_subagents`, `rlm.delete_subagent` e `agent_message.send`. Cada uso
continua dependente de autorização humana explícita, limites e profundidade 2
apenas na sessão raiz, nunca global. Os papéis `maint-*` não acessam
`config/roles/`, champion, challenger ou autoridade do ciclo científico.

CPython 3.14 é a linha operacional canônica deste checkout, registrada em
`.python-version`; todos os launchers Python do projeto usam exclusivamente
`$ROOT/.venv/bin/python`. O bootstrap cria ou valida essa linha e recusa uma
`.venv` movida, quebrada ou de outra minor, em vez de cair para `python3` ou
`pip` do sistema. `requires-python >=3.11` continua sendo o piso do pacote e a
CI conserva 3.11--3.13, acrescentando 3.14. Esses jobs provam compatibilidade
em venvs próprios; não constituem múltiplos runtimes simultâneos de uma
operação local.

A skill declara suas dependências runtime e mantém uma fonte única de versão.
A validação de schemas usa um checker RFC 3339 estrito do projeto em todas as
fronteiras, independentemente de extras opcionais do jsonschema. Pins podem
avançar apenas para versões já disponíveis e exercitadas localmente nesta
mudança; a ausência de consulta remota será relatada, portanto nenhum pin será
chamado de “mais recente” sem nova auditoria autorizada.

A compatibilidade Prime anterior fica supersedida para a instalação local
0.9.5. Spawn usa `await rlm.spawn(prompt, name=...)`; o objeto listado por
`list_subagents()` é normalizado por contrato distinto do handle de admissão;
e o launcher fornece paths reais para skill e prompt. Presença e assinatura
da API não provam execução live, seleção de modelo bem-sucedida ou autorização.
Nenhuma sessão científica ou modelo será iniciado durante a implementação.

A limpeza remove apenas código privado, imports e requisições sem consumidor
comprovado. Scripts numerados, APIs públicas dormentes, hooks de framework,
endpoints, schemas e os 21 papéis permanecem até ADR específico. Toda mudança
será coberta offline por testes focados, regressão, compilação, shells, JS,
`bin/check.sh`, `git diff --check` e o checkpoint canônico.

## ADR-043 — Segmentos canônicos de linhas na seleção de contexto M6

**Status:** Implementado e validado offline. **Data:** 2026-09-08.

O contrato de seleção M6 passa a ter duas versões explícitas. `1.0.0` preserva
sem migração o manifesto histórico cuja unidade é uma página integral.
`2.0.0` seleciona somente segmentos inclusivos de linhas contíguas já presentes
em `normalized.json`, identificados pela tripla numérica fornecida pelo operador
`página:linha_inicial:linha_final`. O operador não fornece texto, bytes, prompt,
hash, path de conteúdo, intervalo por byte ou instrução para escolha automática.

O segmento `2.0.0` contém locator estrutural derivado, página, limites, tamanho
e SHA-256 dos bytes canônicos reconstruídos. O topo do manifesto vincula run e
binding M3, artefato extraído e bytes de `normalized.json`, além de tamanho e
SHA-256 agregados da sequência exata dos fragmentos em ordem canônica por
`(página, linha_inicial, linha_final)`. Segmentos vazios, invertidos, ausentes,
duplicados ou sobrepostos são recusados. Segmentos adjacentes continuam
distintos: não existe merge, expansão, preenchimento de lacuna ou inclusão de
contexto não declarado.

Um único parser/materializador versionado revalida `SOURCE_READY`, identidade
M3, locator, limites, associação linha-página, hashes individuais, hash
agregado, ordem e manifesto canônico. Essa mesma materialização é consumida
pelo preflight e pelo caminho de execução; o corpo HTTP estruturado construído
a partir dela permanece a fonte da admissão. A inspeção offline expõe somente
metadados, hashes e tamanhos, inclusive headroom, nunca texto científico,
prompt, resposta, PDF ou credencial.

A ferramenta de criação continua inerte sem `--create`, publica somente em
destino novo sob a allowlist e rejeita symlink, traversal, path absoluto,
arquivo não regular e destino existente. O M3 e manifests `1.0.0` não são
reescritos. Toda falha determinística ou overflow antecede attempt, route,
ledger, reserva, receipt e backend. Permanecem inalterados
`context_limit=8192`, mínimo W11 de 2.048 tokens, margem 512 e a fórmula
`ceil(bytes_do_corpo_HTTP / 4 * 2) + saída_reservada + 512`, assim como uma
chamada, zero retry/fallback/refund implícito, `FAILED_OUTPUT`, `UNCERTAIN`,
ordem operacional e defaults fail-closed.

Segmentos menores podem melhorar admissão e rastreabilidade, mas não determinam
quais trechos são cientificamente pertinentes. Essa escolha continua humana e
uma seleção criada não autoriza modelo, Ollama, Prime Agent, endpoint, rede,
API paga ou execução científica.

## ADR-042 — Smoke oficial M6 limitado a uma tarefa routed

### Perfil adicional Ollama 0.40.2 — 2026-11-17

O Snap instalado declara 0.40.2 e seu binário regular possui SHA-256
`8ff456e3f8c08b7fb211857c634d4df8e1a84cacaaf5b9e7b6bbf89e0f9ae8e0`.
Os seis marcadores estáticos da rota e do envelope JSON Schema estão presentes.
O serviço loopback reporta 0.40.2 e o serviço Snap listener está ativo. Este
perfil é adicionado ao contrato de auditoria offline já existente. O resultado
continua sem provar obediência do modelo ou a identidade do executável do
processo root, que não pôde ser lida pelo usuário não privilegiado.

**Status:** Endurecimento implementado e validado offline. **Data:** 2026-09-07.

O primeiro smoke M6 terá uma entrada própria e executará exatamente uma
`AgentTask`, restrita a `S10` ou `W11`, numa raiz nova, isolada e create-only.
Uma tarefa é suficiente para provar a fronteira operacional routed e limita a
superfície de custo, ambiguidade e evidência antes de ampliar a execução. M7,
júri, síntese, iteração e continuação automática ficam fora; o entrypoint
persiste STOP explícito após a primeira cadeia terminal.

A CLI exigirá modelo, endpoint HTTP com host literal `127.0.0.1`, deadline UTC
absoluto, raiz M3, run M3 e raiz nova da tentativa. O contrato fixa uma chamada,
uma unidade concorrente, zero retries, um ciclo, custo máximo zero,
`deny_remote`, target único e nenhum fallback. Habilitação e autorização humana
são booleanos distintos e falsos por padrão em cada invocação live. Dublês só
podem ser liberados por booleano da API de teste, nunca por JSON persistido ou
opção da CLI. A deadline deve comportar o timeout completo antes da rota e da
reserva; não existe fallback silencioso de modelo ou endpoint.

O root M3 é tratado somente para leitura. O `ingest-<sha256>` explícito deve
estar em `SOURCE_READY`; PDF congelado, source identity, manifests, champion e
as três árvores de artefatos são revalidados pelos verificadores canônicos
antes da construção de contexto e novamente antes de route. Symlink, travessia,
ausência, manifest incompleto ou divergência de hash falham fechados. Não há
OCR, aproximação, PDF alternativo ou evidência histórica como fallback.

Routing, reserva, admissão, backend, inference receipt e reconciliação usam
os componentes M12/M12.5 existentes. Os insumos e o binding M3 são write-once
na nova tentativa; a origem M3 e tentativas anteriores nunca são escritas.
Falha pré-envio não produz receipt nem gasto. Erro ambíguo pós-envio permanece
`UNCERTAIN`, sem retry, release ou refund automático. Esta implementação é
preparação operacional: não autoriza modelo, endpoint ou run científica.

### Emenda: seleção estrutural M3 e barreira pré-attempt

A evidência M3 real mostrou que enviar o pacote extraído integral não é uma
admissão operacional válida: `text.txt` tem 316.739 bytes e, com
`context_limit=8192`, `max_output_tokens=512` e overhead de 512 tokens, o teto
materializável preliminar é 28.672 bytes. Aumentar contexto não é a correção
padrão porque apenas deslocaria o limite, ampliaria custo e não tornaria a
escolha documental explícita ou auditável. Truncamento automático também é
proibido.

M3 já fornece em `normalized.json` blocos integrais por página, cada qual com
`page`, `line_start` e `line_end`. O smoke adotará essa unidade estrutural
existente: o operador escolhe explicitamente um ou mais blocos, e uma ferramenta
offline create-only deriva um manifesto canônico sem texto livre ou paths de
conteúdo. Run, binding M3, hash do artefato extraído, hash de `normalized.json`,
locator de cada bloco e SHA-256 dos bytes canônicos de cada fragmento tornam a
correspondência verificável. Selecionar “as primeiras N páginas”, cortar por
tamanho, usar OCR, semântica aproximada ou inventar fallback não é permitido.

A barreira definitiva acontece antes da criação da tentativa: M3, manifesto,
schema da tarefa, prompt compilado, wrapper, contexto selecionado, saída
reservada e overhead precisam passar juntos. Falta, adulteração, hash
divergente, locator não permitido, traversal, symlink ou overflow resulta em
`BLOCKED` JSON sem criar `attempt-*` e sem route, reserva, ledger, backend,
receipt ou custo. A tentativa só pode ser criada após essa prova; então guarda
write-once o manifesto exato, hashes e decomposição de admissão usados. M3 e a
seleção são revalidados outra vez imediatamente antes de route/reserve/backend.

Falha depois da criação e antes do envio conserva outcome terminal durável
quando o I/O permitir; falha real de publicação continua propagada. Ambiguidade
pós-envio permanece `UNCERTAIN`, sem retry, fallback, release ou refund. Esta
emenda não adiciona M7, segunda chamada ou autorização real e deixa ao operador
a decisão científica futura de quais blocos estruturais selecionar.

### Emenda: relógio canônico da autorização live

A primeira tentativa W11 autorizada foi bloqueada com
`BudgetAuthorizationError` antes da reserva e do backend. O ledger padrão
capturava seu relógio no construtor; o smoke produzia `approved_at` depois com
uma segunda leitura independente de `datetime.now()`. A diferença de
microssegundos tornava a autorização da própria execução aparentemente futura
para o relógio anterior do ledger.

O M6 passa a emitir `approved_at` pela mesma instância de relógio canônica que
o `BudgetLedger` usará para validar a reserva. A regra geral do ledger não muda:
não existe tolerância temporal e autorização realmente futura ou expirada,
assim como qualquer divergência de run, configuração, perfil, política de
rota, target, tokens, custo ou deadline, continua falhando fechada. A ordem
`route -> reserve -> admit -> backend -> receipt -> reconcile`, o limite de
uma chamada, zero retry/fallback e `UNCERTAIN` pós-envio permanecem intactos.

A tentativa
`attempt-ae3833b6-2e37-4e8a-86d1-e4f288f56d67` permanece congelada e não será
retomada nem repetida. Ela persistiu somente a rota: não criou reserva ou
receipt, não chamou modelo, backend ou endpoint e não gerou custo nem M7. Uma
execução futura requer tentativa nova e autorização humana nova.

### Emenda: corpo estruturado admissível, dialeto explícito e mínimo W11

A admissão oficial passa a ser calculada sobre o mesmo corpo HTTP canônico que
o backend enviaria, não apenas sobre `prompt.encode()/4`. Uma função pura
compõe mensagem, envelope OpenAI-compatible, modelo, teto de saída,
`temperature=0` e o schema científico projetado; preflight e backend consomem
os mesmos bytes. A tentativa registra hashes e tamanhos separados de prompt,
mensagens, schema, `response_format`, envelope e corpo, vinculados por um hash
do manifesto de requisição.

Não existe prova de equivalência entre a aproximação local e o tokenizer do
runner. Por isso, o teto determinístico de entrada é
`ceil(bytes_do_corpo / 4 * 2)`. Somam-se a ele a saída integral reservada e
512 tokens de margem de contexto explicitamente documentada. A contagem de uso
de uma resposta anterior não participa da fórmula. Se o total exceder o limite,
a recusa ocorre antes da criação da tentativa e, portanto, antes de rota,
reserva, backend ou receipt.

O dialeto único é `openai_chat_completions_json_schema`, permitido somente com
o path exato `/v1/chat/completions` e o formato
`response_format={type: json_schema, json_schema: {name, strict: true, schema}}`.
O Ollama local 0.33.2, binário SHA-256
`20cca6e293efd5bbed05b26abba891df7dec75ac3edc640caa5f60eed95c6292`,
foi auditado offline: o executável contém a rota e os tipos/campos OpenAI
`ResponseFormat`, `json_schema`, `strict` e `schema`. O preflight relê hash e
marcadores e vincula a versão auditada a esse hash, sem iniciar o servidor ou
fazer requisição. Ausência ou
divergência bloqueia antes de efeitos; upgrade exige nova auditoria. A prova é
da superfície do envelope, não da conformidade da resposta de um modelo.
Ollama nativo, fallback de dialeto e segunda chamada corretiva ficam fora.

W11 exige `max_output_tokens >= 2048`, sendo 2.048 também o teto recomendado
para a próxima smoke. `context_limit` permanece 8.192; ele não será aumentado
para acomodar a saída. Caso as páginas M3 1 e 3 não caibam sob a nova fórmula,
o operador deverá escolher e criar uma seleção nova, mais compacta e
create-only, sob autorização separada. O payload do modelo continua contendo
somente campos científicos; LOOP deriva identidade e protocolo, e o schema
canônico fechado permanece inalterado.

## ADR-040 — Contexto escalonado para agentes sem perda de autoridade

**Status:** Implementado localmente. **Data:** 2026-09-07.

### Decisão

O contexto carregado no início deixa de ser um inventário operacional amplo. O
`AI_CONTEXT.md` gerado preserva fingerprint, frescor, estado/marco corrente,
fronteiras de execução e evidência, últimas sessões materiais e um roteamento
explícito para a fonte autoritativa de cada tipo de tarefa. APIs completas,
schemas, topologia, cobertura, histórico e handoffs continuam versionados, mas
não são injetados por padrão; são lidos somente quando o escopo os exigir.

`AGENTS.md` contém apenas regras transversais: autorização, segredos, evidência
imutável, execução externa, qualidade e ciclo de checkpoint. A skill curta
mantém os contratos operacionais e encaminha detalhes para referência local.
Os adaptadores de cada cliente só apontam à política canônica, evitando cópias
que possam divergir. Claude e Gemini não são superfícies suportadas neste
checkout e seus adaptadores são removidos.

O checkpoint explícito permanece para alterações materiais de código, contratos,
decisões, evidência durável ou handoff solicitado. Perguntas, inspeções
read-only, troca de branch e verificações sem resultado novo não criam entrada
de histórico nem regeneram contexto. `ai_history.py` continua antecedendo a
publicação do contexto quando um checkpoint ocorrer; nenhum arquivo gerado é
editado manualmente.

### Consequências e limites

A redução de contexto não relaxa estados, ações, hashes, receipts, gates,
privacidade, imutabilidade de PDF, STOP, orçamento ou a exigência de autorização
explícita para modelos, Prime, rede e execução científica. A informação removida
da carga inicial não é descartada: permanece em `docs/AI_HISTORY.md`,
`docs/ai_snapshot.json`, ADRs, planos, schemas, código e testes, todos
alcançáveis pelo roteamento do contexto compacto.

## ADR-041 — Barreira operacional routed antes do primeiro smoke

**Status:** Concluído localmente. **Data:** 2026-09-07.

O ledger tratará qualquer reserva `UNCERTAIN` como barreira absoluta a uma nova
rota ou reserva de inferência. A inspeção e a reconciliação explícita continuam
possíveis, mas `InferenceRuntime.execute()` não poderá usar a rota normal como
forma de repetir ou contornar uma chamada ambígua. O bloqueio ocorre antes da
decisão de rota persistida e não depende de esgotar algum limite numérico.

Cada inferência routed reserva exatamente uma unidade de concorrência. Para uma
chamada live, um deadline UTC absoluto é obrigatório: a reserva o grava antes do
backend, o ledger o recupera em reinicialização e rejeita timeout estimado que
ultrapasse o prazo restante. O deadline é uma entrada específica do run e não
uma data configurada globalmente ou reutilizável.

Contexto de arquivo será sempre contido e limitado. Um arquivo direto deve ser
regular; um diretório M3 canônico só expõe os membros fixos `manifest.json` e
`text.txt`, em ordem determinística, sem descoberta recursiva. Um arquivo maior
que o máximo físico possível para o contexto é recusado antes de ser lido. O
cálculo final continua canônico e fail-closed. A seleção de excertos do smoke
M6 é uma etapa separada e não será inventada por truncamento.

O readiness report representará somente as modalidades habilitadas: um caminho
local gratuito não precisa declarar alvo remoto ou preço, mas autorização por
run continua requisito para `live_ready`. Defaults inertes permanecem
`configuration_ready=false` e `live_ready=false`.

A validação local aprovou 85 testes focados M12/M12.5/M12.5.1, a regressão
integral de 514 testes, `bin/check.sh`, compilação dos módulos alterados e
`git diff --check`. Nenhum modelo, Prime Agent, endpoint, rede, PDF real ou
run foi iniciado.

## ADR-039 — Ciclo local autorizado por composição das APIs canônicas

### Continuação M8–M10 — 2026-11-17

Após gates aprovados, a entrada local usa os adaptadores routed M8, diagnóstico,
decisão, finalizador e auditoria canônicos. A invocação `run` fornece autorização
explícita e prazo UTC absoluto, associado ao ledger antes da primeira reserva.
O controle verifica STOP e interrupção antes das chamadas do júri e das etapas
posteriores. A CLI informa sucesso apenas após auditoria da disposição aplicada.
Evidência matemática continua dependente de verificação independente adequada.

O ciclo sintético usa até 12 chamadas sequenciais, sem retry, com teto de
2.048 tokens de saída por target. Antes de cada reserva, o corpo HTTP exato é
estimado com o mesmo fator conservador e a mesma margem de contexto do smoke
M6. A admissão rejeita requisições que excedam o contexto configurado.
O catálogo loopback é filtrado pela gramática de IDs antes da comparação com os
targets explicitamente escolhidos, preservando a rejeição de IDs inseguros na
configuração da tentativa.
A ativação usa o `base_hash` produzido pelo bootstrap do orquestrador e falha
se essa identidade estiver ausente, sem inferi-la do evento `SOURCE_READY`.
As tarefas do ciclo sintético usam a fonte LaTeX, a rubrica e os locators do
blackboard em vez do snapshot integral. W11 propõe explicitar a substituição
na prova. Os demais workers adicionam apenas notas de texto de seu papel e
W22 solicita a validação da afirmação sintética. A checagem independente
confere as operações antes do merge. O limite de contexto continua valendo.
A janela configurada da tentativa sintética passa a 16.384 tokens, em
correspondência com `num_ctx` nos aliases locais dos modelos. Cada tentativa
mantém os limites vinculados ao plano que a criou.
O ledger local acompanha o relógio UTC e o monotônico do processo durante a
execução. O timestamp da autorização usa a mesma fonte UTC do ledger.
A estimativa ajustada de M8 é aplicada antes da execução e usada na mesma
requisição que o adaptador revalida ao receber o veredito.
O verificador sintético admite a revisão conhecida também sem a quebra de
linha final. O merge mantém exatamente os bytes da proposta aceita.

### Saída estruturada M8 e modelo local — 2026-11-17

A primeira tentativa local completa até M7 alcançou `GATES_PASSED`, mas o
primeiro veredito M8 terminou com `schema_invalid` no limite de 1.000 tokens.
O target já autorizava 2.048 tokens; o adaptador roteado usava seu padrão
independente de 1.000. A CLI passa agora `target.max_output_tokens` ao adaptador
antes da estimativa do corpo e da admissão de contexto. Na tentativa seguinte,
o veredito usou exatamente os 2.048 tokens permitidos e também falhou na
validação do schema. O recibo registra 1.555 tokens de entrada e
`schema_invalid`; a saída bruta não é persistida, então o truncamento não está
confirmado.

O digest local `0db039dbedea` foi identificado como
`maternion/spark-x2.5-heretic:4b-q6_K`, 4,1B parâmetros, contexto declarado de
1.048.576 tokens. Um alias separado, `loop-primer-juror-spark:16k`, fixa
`num_ctx=16384`; o alias e o modelo original permanecem distintos. O target de
júri reserva 4.096 tokens de saída e o target produtor mantém 2.048. O plano da
CLI limita duração, chamadas, retries e custo externo aos valores autorizados.

### Júri pequeno para o artigo sintético

Preparar a próxima tentativa com Qwen2.5 1.5B Instruct Q4_K_M no júri e na
meta-revisão. O modelo tem 1,54 bilhão de parâmetros e janela nativa de
32.768 tokens. Os aliases locais `loop-primer-juror-qwen25:16k` e
`loop-primer-juror-qwen25:32k` aplicam `num_ctx=16384` e `num_ctx=32768`
aos mesmos pesos. Usar a rota compatível com JSON Schema como caminho
principal. A seleção altera apenas o júri da nova tentativa.

A primeira tentativa com Qwen produziu seis pareceres válidos em 45 segundos
somados pelos recibos. A meta-revisão terminou com `schema_invalid` em três
segundos e 87 tokens de saída. Como o recibo contém apenas o hash da resposta
inválida, a regra específica que a rejeitou não pôde ser identificada. O
prompt próprio da meta-revisão descreve os campos e as condições de veto e
indica locators presentes nos resumos recebidos. O runtime acrescenta ao log
uma categoria de rejeição fixa para distinguir JSON inválido, schema e
contrato. A validação canônica e os recibos existentes permanecem intactos.

A segunda tentativa com Qwen isolou a rejeição no schema da meta-revisão,
com 61 tokens de saída e os seis pareceres válidos preservados. O formato
enviado ao modelo na versão v8 pede `verdict`, `explanation` e um
`evidence_locator` dos resumos recebidos. O veredito usa três valores
mutuamente exclusivos. O adaptador deriva os booleanos e reaproveita a
explicação dada pelo modelo como motivo quando há veto. O formato antigo
continua disponível para requisições anteriores. A validação do schema
canônico permanece obrigatória antes de publicar o meta-parecer.

### Verificação do pedido de parecer extra

A execução real com meta-parecer v8 válido registrou `CYCLE_COMPLETE` com
`REQUEST_EXTRA_JUDGMENT`. Um comando de auditoria separado revalida a cadeia
de evidências e o registro imutável do pedido. A auditoria de entrega M13
continua aceitando apenas `PROMOTE`, `ARCHIVE_PARETO` e `REJECT`. A instrução
do júri reforça o uso dos IDs neutros ao avaliar a prova e comparar os textos,
sem mudar o teste de inversão, a rubrica ou a política de disposição.

### Recuperação de overflow antes da inferência — 2026-11-17

O plano local inclui variantes 16k e 32k do mesmo modelo e as fixa no hash da
política antes de qualquer chamada. O preparador da requisição mede o corpo HTTP
exato nas variantes, mantém a requisição corrente e deixa o roteador escolher a
menor janela que comporta entrada, saída e margem. Essa correção ocorre antes da
reserva e do despacho, não altera hashes nem repete inferência. O limite maior
de 32k evita alocar a janela nativa de 1M, que excede o contexto requerido pela
fixture e pode exceder a memória disponível. Erro de contexto retornado depois
da admissão não recebe retry automático: sem prova de não consumo, a reserva
continua `UNCERTAIN`.

### Verificação restrita da fixture — 2026-11-17

A fixture sintética verifica por comparação integral as fontes inicial e
revisada conhecidas, confere a afirmação vinculada ao pedido W22 e recalcula a
igualdade antes de registrar a evidência M7. A verificação se aplica somente ao
artigo sintético e rejeita variantes de fonte, afirmação ou prova.

**Status:** Implementado; nova validação real M3 aprovada. **Data:** 2026-09-07.

Uma única entrada local prepara uma raiz create-only em `runtime/local-full-cycle/`
e compõe os componentes existentes. O identificador M3 continua derivado do PDF;
a raiz nova isola autorização, configuração e reservas das tentativas anteriores.
Todos os departamentos usam `routed`. Um produtor local e um jurado local de
pesos distintos, em grupos distintos, são requisitos anteriores à inferência.
A consulta de metadados usa somente loopback literal, sem proxy/redirect; não
inicia servidor de modelo, não instala nem lê credenciais.

A configuração integral, hashes de insumos, autorização explícita, orçamento e
deadline são publicados antes da primeira chamada. Defaults do checkout
permanecem inertes. A CLI recebe uma allowlist explícita, impõe um ciclo e os
tetos autorizados, usa backends locais registrados e oferece inspeção/retomada
explícita. Reservas incertas são barreira absoluta para novas chamadas;
nenhuma resposta científica inválida é reparada ou recebe fallback de modelo.

STOP e SIGINT impedem a próxima fronteira; a operação atômica em curso pode
terminar antes da pausa. O deadline é interno, não reiniciado na retomada.
Pré-envio comprovado admite no máximo uma tentativa adicional dentro da mesma
fronteira; pós-envio ambíguo é UNCERTAIN, sem repetição nem reembolso.

M7 reprovado preserva seus artefatos e o estado anterior à avaliação. M8/M10 não
podem emitir julgamento ou Decision sobre candidato sem gates aprovados.
Aprovação matemática exige evidência independente real; a CLI não chama
`record_math_verification` para produzir atestação fictícia. A disposição de
ciclo validada não equivale a sucesso científico nem ao pacote terminal FINALIZE.

A primeira tentativa isolada, `attempt-55081d47-a57f-4d21-846c-54f0aaa5ef0e`,
chegou a `INGESTED` para
`ingest-7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d`.
A reconstrução LaTeX M3 não compilou com segurança; `SOURCE_READY` não foi
emitido. Esse bloqueio conserva o PDF congelado e os eventos M3 e impede M6--M10:
não houve inferência, reserva, receipt, gate, júri, decisão nem custo externo.

### Correção M3 posterior autorizada

`reconstructed.tex` é uma representação auxiliar de compilação, distinta de
`normalized.json`, que preserva o texto extraído. A reconstrução aceitará apenas
ASCII seguro: cada metacaractere TeX será escapado, cada controle e código Unicode
não ASCII será convertido em marcador literal e as linhas serão segmentadas sob
limite fixo. Não há comandos derivados do PDF, `shell-escape`, pacotes extras ou
acesso dinâmico a arquivos.

Uma falha de compilação permanece fail-closed em `INGESTED`, mas expõe uma
classificação limitada e hash-bound. O diagnóstico offline correspondente é
create-only em `runtime/m3-diagnostics/`, usa exclusivamente o PDF allowlisted
e registra somente metadados técnicos limitados; a tentativa que falhou não é
retomada, reescrita nem usada para iniciar modelos.

Os testes da entrada local não dependem do PDF ignorado do checkout: a fixture
cria bytes sintéticos locais suficientes para validar a fronteira de preparação.
Isso preserva a separação entre a evidência real e a CI pública.

### Correção do inventário autor--ano na validação real

A primeira nova raiz M3 autorizada confirmou `LATEX_OK`, mas permaneceu em
`INGESTED` porque `reference_coverage` era 88/142. A causa é interna e
determinística: o mesmo classificador reconhecia autor--ano apenas como
candidato, não como referência inventariada, e aplicava `re.I` ao padrão
inteiro, anulando a intenção de `[A-Z]` no sobrenome.

O inventário passará a reconhecer o formato capitalizado autor--ano que já faz
parte da gramática fechada de candidatos. A comparação sem distinção de caixa
ficará restrita aos marcadores explícitos `doi:` e `arXiv:`; texto minúsculo
genérico seguido de ano não será aceito por esse ramo. Esta decisão não reduz o
limiar, não ignora candidatos, não introduz OCR ou heurística semântica e não
altera a transcrição em `normalized.json`; somente torna coerentes as duas
projeções determinísticas usadas pelo gate.

A tentativa corrigida
`attempt-e4686df9-2fbe-49f3-9f4f-f6358adbd211` chegou a `SOURCE_READY` com
133 referências inventariadas para 133 candidatas e preservou o PDF de entrada
sob o SHA-256
`7a888ab156684c927bd017fd24d4ca28650bedc88f9709b6bae3046593a76d9d`.
Os hashes de diretório publicados foram
`6bbde95bfed9672d457c80ee313428ff20bc6e1cfaf277688fbb1080b874ff99`
para o original,
`4e8807922f5ec6ef63b2e7e6d4db183eae20e770f4a0e1300f731320f641e100`
para a extração e
`0e1fdadc31b8f5c877eea7c1105eeeec6a831bafc34bfe0f1f1fa720bfff97a1`
para o render. A validação não atravessou M3 nem iniciou modelo, backend,
reserva, rede ou custo.

### Fronteira de publicação da evidência M3 real

As raízes create-only em `runtime/m3-real-attempts/` preservam evidência local
do PDF real, seus derivados, journals e diagnósticos. Elas não são fonte
versionada: o `.gitignore` deve impedir sua inclusão acidental em commit ou
PR. O inventário de handoff as trata como runtime canônico, portanto registra
somente caminho, tamanho e SHA-256; ele não processa texto extraído, imagens ou
outros bytes da evidência como arquivos comuns. A evidência permanece no
checkout e não pode ser movida, removida, reescrita ou substituída por essa
separação de publicação.



## ADR-038 — M14: inicialização exclusivamente pelo servidor local canônico

**Status:** Implementado e validado offline. **Data:** 2026-09-06.

### Contexto

A interface M14 depende de assets sob `/assets/` e da API versionada
`/api/v1`. Abrir `control_center_static/index.html` por `file://` não cria essa
origem HTTP nem fornece a API canônica; converter os assets para caminhos
relativos apenas ocultaria a indisponibilidade operacional e produziria uma
Central standalone incompleta.

### Decisão

O único caminho oficial de início é um launcher local versionado que valida a
raiz do projeto e executa exclusivamente
`python3 -m article_loop.control_center` com `PYTHONPATH` do pacote local,
`--root` da raiz validada, `--host 127.0.0.1` e uma porta local explicitamente
validada. O launcher não recebe host, comando arbitrário, root arbitrária nem
opções de execução. A UI conserva URLs absolutas para assets e API, mostra um
aviso discreto de que `file://` é não suportado, e a documentação fornece a URL
HTTP local e o encerramento por `Ctrl-C`.

### Consequências e limites

Não há servidor HTTP alternativo, CDN, telemetria, proxy, acesso remoto,
terminal, bootstrap, `run_cycle`, inferência ou Prime Agent. O bind e as
verificações Host/Origin do `LocalControlHTTPServer` permanecem a fronteira de
segurança; trocar somente a porta não relaxa essas proteções.

### Emenda de runtime canônico — 2026-09-18

A ADR-044 supersede somente o interpretador operacional desta decisão: o
launcher atual executa
`$ROOT/.venv/bin/python -m article_loop.control_center`. A decisão original e o
comando `python3 -m article_loop.control_center` permanecem acima como registro
histórico. Servidor, host, porta e limites de segurança não mudam.

## ADR-037 — M14: Central de Controle local como camada de projeção e comando canônico

**Status:** Implementado e validado offline. **Data:** 2026-09-06.

### Contexto

M13.2 já possui estado durável, receipts, orçamento hash-bound, routing
fail-closed e APIs públicas de controle, mas não uma superfície local única
para observar evidência confirmada ou solicitar as operações suportadas. Ler
logs informalmente ou escrever JSONL a partir de uma interface criaria uma
segunda fonte de verdade e poderia violar a cegueira do júri, a contabilidade
ou as pré-condições da finalização.

### Decisão

1. A Central será um servidor Python project-local, versionado em `/api/v1`,
   que só faz bind em `127.0.0.1`. Host, Origin e CSRF serão verificados; não
   haverá CDN, telemetria, proxy público, shell remoto, escrita de arquivos
   genérica ou endpoint para iniciar inferência, `run_cycle` ou `bootstrap`.
2. Projeções de runs, timelines, snapshots, orçamento, erros e artefatos
   chamarão leitores canônicos e validarão contenção/symlinks. O servidor não
   escreverá nem reconstituirá estado científico em leituras. Em particular,
   `BudgetLedger` terá uma variante de status explicitamente read-only que não
   emite alertas, não cria logs/diretórios e falha fechada diante de corrupção.
3. Eventos da Central terão cursor estável derivado de fontes duráveis já
   confirmadas. SSE entregará backfill por cursor e heartbeats locais; cliente
   reconecta, deduplica por cursor e usa polling read-only se o stream cair.
   A Central nunca afirma que um evento ainda não persistido ocorreu.
4. Os POSTs de `preflight`, `checkpoint`, `pause`, `resume`, `stop` e
   `finalize` recebem confirmação, `Idempotency-Key` e hash/versão esperados,
   verificam pré-condições, e delegam somente às APIs públicas existentes. O
   resultado estruturado é acompanhado por uma entrada atômica no ledger
   separado da Central; um replay com a mesma chave retorna o mesmo resultado.
   Nenhum controle aceita adapter arbitrário ou autorização de dublê.
5. Os únicos caminhos configuráveis serão a allowlist dos arquivos YAML
   versionados existentes (`system`, `budgets`, `gates`, `decision-policy`,
   papéis e rubrica). A UI será gerada a partir de descritores tipados; não
   haverá editor YAML. Todo rascunho contém hash-base, validação estrutural e
   cruzada, diff e impacto para futuras runs. Aplicar escreve somente o arquivo
   permitido com staging, fsync, `os.replace` e fsync de diretório, e registra
   hashes antes/depois no ledger da Central. Segredos e referências sensíveis
   são redigidos em respostas e auditoria.
6. Configuração vinculada a uma execução continua imutável. Até que o produto
   publique hashes globais por run para todas as superfícies, a Central bloqueia
   conservadoramente a aplicação de qualquer rascunho quando houver uma run
   não terminal; isso impede uma mudança observável por execução ativa sem
   inventar vinculação retroativa.
7. A reserva de idempotência e a aplicação de configuração são serializadas
   por locks dedicados entre threads e processos. Os locks cobrem a sequência
   completa de verificar, revalidar e persistir: duas aplicações baseadas no
   mesmo hash não podem ambas vencer, e uma operação canônica só pode ser
   chamada uma vez para uma mesma chave de idempotência.

### Consequências e limites

A Central aumenta a auditabilidade operacional, não a autoridade da UI. O
estado canônico, gates, cegueira, políticas, receipts e exigência de
autorização humana permanecem no LOOP. Alterar `enabled: true` em rascunho não
é autorização de run: provider, política de conteúdo, orçamento, preflight e
autorização hash-bound continuam obrigatórios e a Central não chama backend.
O primeiro runtime real permanece posterior e requer a autorização explícita
de escopo, provedor e orçamento do usuário.

## ADR-036 — M13.2: hardening estrutural de fronteiras de execução e júri

**Status:** Implementado e validado offline. **Data:** 2026-09-06.

M13.2 é limitado a quatro lacunas estruturais, sem introduzir configuração ou
execução live. No M6, `FakeRLMAdapter` declara `is_test_double=True`; uma
execução não-dry-run aceita `PrimeRLMAdapter`, o adaptador operacional dual
identificado pelo próprio projeto, ou um dublê marcado autorizado pelo
parâmetro de API estritamente booleano `allow_test_doubles=True`. Nenhuma
entrada JSON ou CLI transporta essa autorização. Adaptador ausente, adaptador
arbitrário não-Prime sem essa identidade operacional e valor que não seja
`bool` falham antes de qualquer escrita de estado, receipt ou admissão.
Um dublê injetado como adaptador Prime interno do adaptador dual também é
exposto como dublê do M6; portanto, não pode atravessar esse contêiner quando
a autorização explícita estiver ausente.

Antes de materializar contexto para inferência routed, o runtime relê uma vez
em bytes `task.json`, `view.json` e `prompt.txt`, exige arquivos regulares sem
symlink sob a raiz de workspace autorizada e compara cada SHA-256 ao hash
canônico já persistido pelo contrato M6. A divergência precede route, reserve,
admit, backend e qualquer novo receipt; não há um segundo protocolo de hashes.

As publicações continuam na ordem temporário, `fsync` do arquivo, `os.replace`
e `fsync` do diretório-pai. Somente `EINVAL` e `ENOTSUP` (incluindo o alias
`EOPNOTSUPP`, quando houver) são tolerados, exclusivamente ao abrir ou
sincronizar um diretório e somente como "fsync de diretório não suportado".
Qualquer outro `OSError` é erro de publicação e deve propagar.

Para o júri, comandos LaTeX conhecidos são reconhecidos somente em fronteiras
de comando válidas e removidos integralmente com seus argumentos. Macros
desconhecidas cujo nome comece com prefixo identitário são rejeitadas antes da
apresentação; texto comum de autoria também é removido. Assim, formatos LaTeX
já aceitos permanecem compatíveis, mas nenhum resíduo de macro identitária é
entregue ao jurado.

A validação local aprovou as suítes focadas M6, M2, M8 e M12.5.1, além da
regressão integral de 474 testes com 1 skip, `bin/check.sh`, compilação dos
módulos Python alterados e `git diff --check`. Nenhum modelo, rede, Prime Agent,
PDF real, commit ou push participou dessa validação.

## ADR-035 — M13.1: julgamento routed com identidade de avaliador separada

**Status:** Implementado e validado offline. **Data:** 2026-09-05.

Implementar adaptadores das interfaces M8 existentes, usando InferenceRuntime,
ModelRouter, InferenceStore e BudgetLedger. Projeções internas dos schemas M8
preservam propriedades, definições locais e condicionais científicos; rejeitam
referências externas e campos sem classificação. Nenhum schema canônico muda.
O contexto de protocolo imutável participa da identidade da requisição; o
output canônico é composto e validado antes da publicação no inference store.

Júri: LOOP fornece schema_version, verdict_id, comparison_id, juror_id,
candidate_neutral_ids, content_hashes, presentation_order, order_seed,
rubric_version e submitted_at. Modelo fornece dimension_scores, outcome,
winner_neutral_id, correctness_math_pass e evidence_locators.
Meta: LOOP fornece schema_version, meta_verdict_id, meta_reviewer_id,
comparison_id, gate_report_id, consistent_verdict_count, divergence_count e
reviewed_at. Modelo fornece confirmed, vetoed, veto_reason, explanation e
evidence_locators. Validadores semânticos M8 continuam obrigatórios.

Avaliadores não são papéis RLM: os 21 IDs canônicos e sua topologia permanecem
inalterados. Uma requisição de avaliador usa `role_id: null`,
`actor_kind: "evaluator"`, `actor_id` canônico de jurado ou meta-reviewer e um
`routing_role_id` existente. Este último é somente a autoridade de roteamento e
o seletor de política/contabilidade; não é identidade do ator nem cria um novo
slot lógico. A autorização live consulta o `routing_role_id`; a conta por papel
permanece vazia para avaliadores, enquanto os demais limites continuam sendo
aplicados.

As identidades de ator e de routing participam do hash de requisição e da
decisão de rota. Quando esses campos estão ausentes, a serialização, hashes,
call ID, payload de reserva, receipt e manifesto legados preservam seus bytes.
Receipts de avaliador são exclusivamente `1.2.0` e exigem `role_id: null`,
identidade de ator, autoridade de routing e schema jury/meta compatível. Os
contratos fechados `1.0.0` e `1.1.0` continuam sem esses campos.

Independência é resolvida pelo router a partir do target produtor; language e
structured_output são as capacidades mínimas. Contexto do modelo contém somente
dados cegos delimitados como não confiáveis; metadados internos permanecem fora
do prompt. Adaptadores operacionais não podem ocultar um backend fake ou
reutilizá-lo em modo live. A receipt e o output durável permitem replay de
júri/meta sem nova inferência.

A validação offline aprovou 14 testes dedicados M13.1, 135 adjacentes, o check
M13 com 25 testes e 465 testes na regressão completa, sem falhas, erros ou
skips. Configuração e autorização live permanecem ausentes.

### Auditoria de entrega dos avaliadores roteados — 2026-11-17

`verify_delivery` usa os vereditos M8 já revalidados pelo finalizador.
Cada receipt M13.1 deve corresponder ao ator, ciclo, schema e hash da
serialização canônica de inferência de um veredito publicado. O vínculo é
único por veredito. Todo receipt deve manter rota, output durável e reserva
reconciliada, com uso conferido. A exigência de correspondência dos workers
roteados com as propostas aceitas em M6 continua valendo. Avaliações legadas
sem chamadas roteadas identificáveis no ledger continuam auditáveis. O
verificador opera somente por leitura, com os schemas e artefatos existentes.

## ADR-034 — M13: aceitação offline e auditoria independente da entrega

**Status:** Aceito para implementação local. **Data:** 2026-09-05.

Compor APIs reais em um ciclo sintético temporário, sem segundo orquestrador.
Dublês determinísticos representam somente Prime, inferência e julgamento.
O verificador reutiliza validadores M3/M7/M8/M9/M10 e confere também o efeito
publicado e seu evento: replay do finalizador não substitui auditoria posterior.

A aceitação cobre disposição de ciclo, original imutável, evidência hash-bound,
recuperação e defaults fechados. Não afirma correção matemática geral nem
integração live. M8 mantém suas interfaces; adaptadores operacionais routed de
júri/meta-revisão são posteriores. Independência por modelo será exercitada
no router com identidades fictícias distintas. Reprodutibilidade semântica e
replay são exigidos; timestamps e metadados das ferramentas não implicam PDFs
byte-idênticos entre hosts. Schemas e contratos científicos permanecem intactos.

## ADR-001 — O repositório possui estado durável próprio

**Estado:** aceito em 2026-08-12.

Sessões, JSONL e artefatos do Prime Agent ajudam a executar e retomar trabalho,
mas não são a fonte de verdade do produto. O article-loop persistirá seus
próprios registros de execução, candidatos, evidências, votos cegos, gates,
promoções e fronteira Pareto em formato versionado e validado.

**Motivo:** sessões podem compactar, expirar, ser retomadas em outro contexto ou
não existir em uma reexecução local. Uma decisão científica precisa de trilha
de auditoria independente do fornecedor/runtime.

## ADR-002 — Topologia lógica 1 + 5 + 15 e profundidade RLM 2

**Estado:** aceito em 2026-08-12.

O gerente geral é a raiz na profundidade 0. Cinco subgerentes são filhos diretos
na profundidade 1. Cada subgerente pode criar no máximo três especialistas na
profundidade 2. A agenda é esparsa e pode executar somente um subconjunto.

**Motivo:** o limite instalado permite criação quando `depth < maxDepth`; definir
o máximo por sessão como 2 representa a topologia inteira e bloqueia uma camada
não solicitada. A configuração global fica proibida.

## ADR-003 — Mensagem curta, arquivo canônico

**Estado:** aceito em 2026-08-12.

Filhos retornam resumo e referência por `agent_message` compatível; análise,
evidência e recomendações completas vivem em arquivo imutável e schema-validado
do projeto.

**Motivo:** o retorno de `rlm()` é só handle e a semântica de `agent_message.mode`
é incompatível entre a documentação principal e o contrato empacotado. Arquivos
canônicos tornam a recuperação e a auditoria independentes da fila de mensagens.

## ADR-004 — Júri cego separado de autoria e promoção

**Estado:** aceito em 2026-08-12.

O júri recebe versões neutras de candidatos, sem identificação do papel autor,
ordem de criação ou status de champion. Votos e rubricas são gravados antes da
decisão de promoção. O gerente geral aplica a regra de decisão após verificar
o gate.

**Motivo:** evitar que a autoridade aparente do papel ou a incumbência do
champion contamine a avaliação.

## ADR-005 — Gates determinísticos locais antes de autonomia

**Estado:** aceito em 2026-08-12.

O produto terá verificadores locais, determinísticos e versionados. Gatilhos
`--autonomous-gate` do Prime Agent, se usados no futuro, apenas invocarão esses
verificadores já definidos e nunca substituirão o registro de gates do produto.

**Motivo:** autonomia e compactação são políticas de continuidade, não prova de
correção. A decisão mantém os testes reproduzíveis e limita custo.

## ADR-006 — Sem chamadas pagas, dependências ou runtime nesta fase

**Estado:** aceito em 2026-08-12.

Esta fase fica limitada a auditoria estática, documentação e inicialização Git.
Não haverá instalação, `/autonomous`, `/refine`, filho RLM, login, leitura de
credenciais ou chamada de modelo.

**Motivo:** requisito explícito de segurança, custo e preservação da instalação.

## ADR-007 — Arquitetura canônica dos Prompts 01–13

**Estado:** aceito em 2026-08-12.

O projeto fixa no Marco 0.5 os 21 papéis identificados, a ativação
RUN/CHECK/SHIFT/FREEZE, os 16 estados, as 9 ações de decisão, as 8 dimensões de
avaliação, os cinco scripts externos e a árvore de paths canônicos documentada
em `docs/architecture.md`.

**Decisão:** M1 e os marcos posteriores devem implementar esses contratos sem
renomeá-los ou deslocá-los. `PDF_ONLY_RECONSTRUCTION` é regime de ingestão, não
novo estado. `correctness_math` é gate duro não compensável. Agentes somente
propõem; merge é a única autoridade de escrita do challenger e nenhum agente
escreve diretamente no champion.

**Motivo:** a sequência dos Prompts 01–13 exige que a estrutura de coordenação,
recuperação, avaliação e finalização seja conhecida antes de existir código. A
decisão reduz ambiguidade entre departamentos, impede deriva de paths e mantém
as garantias de auditoria e custo da arquitetura esparsa.

## ADR-008 — Ordem transacional do pipeline

**Estado:** aceito em 2026-08-12.

**Decisão:** o pipeline segue obrigatoriamente propostas estruturadas,
consolidação departamental, síntese do gerente, merge em workspace isolado,
challenger imutável, gates determinísticos, júri cego, diagnóstico, decisão
canônica, finalizador transacional e destino de promoção, arquivo Pareto ou
rejeição. Merge é o único escritor do challenger e ocorre antes de gates e
júri. A decisão opera apenas sobre um challenger construído e avaliado.
`scripts/05_transactional_finalizer.py` não reconstrói nem modifica conteúdo:
revalida hashes e aplica atomicamente `PROMOTE`, `ARCHIVE_PARETO`, `REJECT`,
`FINALIZE` ou outra ação autorizada. Alterar conteúdo depois do júri exige nova
avaliação.

**Motivo:** separar construção, avaliação e commit impede promover bytes ou
conteúdo diferentes dos avaliados, preservando rastreabilidade e recuperação
atômica do ciclo.

## ADR-009 — Contratos declarativos e validação local do Marco 1

**Estado:** aceito em 2026-08-12.

**Decisão:** configurações e papéis são YAML; envelopes persistidos usam JSON
validado por JSON Schema Draft 2020-12. Cada schema é fechado a propriedades
desconhecidas, identifica sua versão e referencia contratos compartilhados
somente por caminhos relativos versionados. Os testes do scaffold usam apenas
validadores locais já disponíveis e não importam nem iniciam o Prime Agent.

AgentProposal registra evidências, operações, dependências, riscos e versão do
prompt, mas proíbe campos destinados a cadeia de raciocínio privada. A trilha
auditável guarda resultados e justificativas verificáveis, não deliberação
interna de modelos.

**Motivo:** contratos fechados detectam deriva cedo, referências relativas
mantêm o repositório reproduzível e a separação entre evidência e raciocínio
privado reduz risco de retenção indevida sem prejudicar auditoria.

## ADR-010 — Contratos condicionais antes do estado durável

**Estado:** aceito em 2026-08-13.

**Correção cirúrgica (2026-08-13):** alterações estruturadas são normalizadas
sem escolher entre `id`, `kind` e `location`: todos os valores escalares de
cada campo participam da correspondência. Assim, seção, equação e referência
são preservadas inclusive quando `kind` e `location` coexistem. O fecho de
dependências continua bidirecional e transitivo.

O blackboard aceita somente `run_id` simples (`[A-Za-z0-9][A-Za-z0-9_.-]*`),
confina cada componente de `state/blackboard/<run_id>` à raiz resolvida e
rejeita qualquer symlink nesses caminhos gerenciados. A leitura rejeita linha
sem newline ou JSON inválido. Por execução, um lock exclusivo envolve a leitura
de idempotência/conflito e o append; a linha é escrita completa, recebe
`flush`/`fsync` e o diretório é sincronizado. Linhas anteriores jamais são
reescritas.

O planejador usa severidade máxima do impacto, idade, alterações de
dependência, falhas e sinais de plateau/oscilação/diagnóstico como entradas
determinísticas. `RUN` é trabalho novo ou severidade alta; `CHECK` é validação
de prova/teorema, severidade baixa ou primeira falha; `SHIFT` tem precedência
para plateau, oscilação, diagnóstico solicitado ou falhas repetidas; `FREEZE`
significa ausência de chamada e tem tokens, tempo e saídas esperadas vazios.
W22 é obrigatório para teorema/prova e W51+W53 para finalização. Não há
truncamento: se qualquer limite por ciclo, departamento, gerente, papel,
tokens ou tempo impedir cobertura obrigatória, o plano é `paused` com
checkpoint explícito. A seleção e a serialização do mapa são canônicas.

`manager_view` aceita exatamente os cinco pacotes, na ordem `S10`, `S20`,
`S30`, `S40`, `S50`, uma vez cada. Cada item é integralmente um
`DepartmentPacket` válido; `no_change` é seu status canônico, nunca um envelope
alternativo.

**Decisão:** tarefas distinguem subgerentes de especialistas; manifests de
baseline e challenger têm invariantes diferentes; vereditos representam uma
única apresentação cega entre exatamente dois candidatos; e cada ação de
decisão exige sua evidência própria. RunManifest, Event e Snapshot expressam
somente invariantes estruturais necessárias ao Prompt 02, sem antecipar regras
de transição.

M00 permanece sempre em `RUN` e não é destinatário de AgentTask. Contratos
fechados rejeitam campos que revelem champion, autoria ou equipe no júri.

**Motivo:** impedir estados impossíveis e combinações ambíguas antes que sejam
persistidos, mantendo a implementação futura de transições separada dos
formatos canônicos.

## ADR-011 — Log encadeado e snapshot derivado para o estado durável

**Estado:** aceito em 2026-08-13.

**Decisão:** M2 usa um JSONL append-only por `run_id`, com sequência, hash do
evento anterior e hash canônico do próprio evento. O snapshot é derivado do
log, nunca a fonte de verdade, e é reconstituível após interrupção. A escrita
de snapshot/checkpoint usa arquivo temporário no mesmo filesystem, `flush`,
`fsync`, `rename` e nova verificação de hash; o log é protegido por lock
exclusivo por execução. A chave idempotente é única por log e uma repetição com
o mesmo conteúdo devolve o evento existente.

`PAUSED` guarda o estado de retomada e retorna somente a ele; `FINALIZED` e
`TECHNICAL_FAILURE` são terminais. O arquivo `control/STOP` bloqueia o começo
de novas operações, mas não interrompe uma operação que já adquiriu o lock,
preservando sua atomicidade.

## ADR-012 — Recuperação conservadora e identificadores de execução seguros

**Estado:** aceito em 2026-08-13.

**Decisão:** o `run_id` é um identificador simples, não um caminho: aceita
somente letras ASCII, algarismos, ponto, hífen e sublinhado, sem `.` ou `..`.
O store verifica o sinal `control/STOP` depois de adquirir o lock. Linhas JSONL
sem terminador, JSON inválido, eventos incompletos e hashes ou encadeamentos
incompatíveis são corrupção e impedem replay ou nova escrita; não há reparo
silencioso do log. Um snapshot parcial nunca é fonte de verdade: um arquivo
temporário abandonado antes do rename é descartável e, após rename, o snapshot
é sempre revalidado e pode ser reconstruído integralmente do JSONL.

**Motivo:** impedir que uma entrada de caminho escape do repositório, que um
STOP concorra com o início de uma operação ou que uma recuperação transforme
perda/corrupção de evidência em histórico aparentemente válido.

## ADR-013 — Replay semântico e commit transacional do event log

**Estado:** aceito em 2026-08-13.

**Decisão:** o replay valida também a máquina de estados: o evento inicial é
exatamente `NEW`, transições posteriores preservam origem, ciclo e regras de
pausa/retomada, e estados terminais não admitem sucessores. Cada append lógico
é preparado como a versão integral do JSONL em arquivo temporário no mesmo
filesystem, com flush e `fsync`, seguido de `os.replace`, `fsync` do diretório
quando disponível e verificação do arquivo final. Temporários órfãos não são
fonte de estado; corrupção do log canônico nunca é reparada silenciosamente.

**Motivo:** hashes válidos provam integridade criptográfica, mas não que a
história representa uma execução autorizada. A substituição atômica evita que
uma queda exponha uma linha parcial como evento commitado e mantém a repetição
idempotente recuperável após falhas antes ou depois do rename.

## ADR-014 — Validação estrutural integral do evento antes de commit e no replay

**Estado:** aceito em 2026-08-13.

**Decisão:** o store implementa localmente, sem dependência de runtime, todos
os invariantes de `config/schemas/event.schema.json` que se aplicam ao evento:
versão `1.1.0`, campos fechados, identificadores não vazios, chave de
idempotência de até 256 caracteres, `run_id` seguro, inteiros não negativos
sem aceitar booleanos, data ISO 8601 com fuso, payload objeto, hashes de
artefatos únicos e SHA-256 hexadecimal minúsculo, e hashes anterior/próprio
conformes à posição no log. A API `record()` valida os parâmetros expostos
antes de adquirir o lock ou alterar o JSONL; o replay reaplica a mesma
validação estrutural além da cadeia criptográfica e da semântica de estados.

**Motivo:** uma cadeia de hashes recalculada só comprova consistência dos bytes;
não torna um evento fora do contrato canônico confiável. Aplicar o schema nos
dois limites impede tanto commits locais inválidos quanto logs forjados.

## ADR-015 — Ingestão M3 conservadora, offline e versionada

**Estado:** aceito em 2026-08-13.

**Decisão:** a ingestão aceita exatamente `input/inbox/artigo.pdf`, sem
symlinks que escapem da raiz, calcula seu SHA-256 e somente produz derivados
em diretórios identificados por esse hash. Poppler fornece metadados, texto,
páginas renderizadas e imagens; a classificação digital/híbrido/escaneado é
heurística documentada no manifest. OCR permanece opcional e explicitamente
desligado por padrão: ausência de texto em PDF escaneado gera issues em vez de
símbolos inferidos. `source.zip` é inspecionado sem extração insegura e só é
preferido se contiver fontes LaTeX regulares válidas.

O gate `SOURCE_READY` compara páginas, cobertura textual, inventários de
equações e referências e uma amostra visual local segundo limites declarados
em `config/gates.yaml`. A promoção para `versions/champion/v0000` ocorre por
publicação atômica somente após o gate; reingestão do mesmo hash é idempotente
e qualquer divergência de artefato já publicado falha fechada.

**Motivo:** a fonte PDF é evidência imutável, enquanto uma reconstrução é
necessariamente incompleta. Separar as duas e registrar lacunas torna a etapa
reproduzível sem fingir que extração/OCR prova equivalência matemática.

## ADR-016 — Correção final de integridade e recuperação da ingestão M3

**Estado:** aceito em 2026-08-13.

**Decisão:** a ingestão congela PDF e `source.zip` em staging antes
de qualquer inspeção ou transformação; SHA-256 e tamanho serão calculados nos
bytes congelados e novamente verificados. Artefatos e champion serão preparados
em staging, publicados por rename com sincronização e verificados depois da
publicação. A retomada só aceitará conjuntos completos, sem symlinks e com
manifests/hashes mutuamente consistentes; qualquer divergência falhará fechada.

O `run_id` é derivado do SHA-256 integral, e o DurableStore registra
idempotentemente NEW → INGESTED → SOURCE_READY. SOURCE_READY só será emitido
após gate calculado por métricas reais e documentadas; LaTeX e ZIP serão
tratados como dados não confiáveis.

O gate mede texto por página, candidatos versus inventários de equações e
referências e uma amostra visual determinística; limites de PDF/ZIP também
são declarados em `gates.yaml`. A reconstrução trata cada linha como texto não
confiável, escapa caracteres LaTeX e compila com `-no-shell-escape` em diretório
isolado.

**Motivo:** impedir que um byte diferente do validado seja publicado, que uma
queda transforme publicação parcial em sucesso implícito, ou que um manifest
autodeclarado substitua evidência verificável.

## ADR-017 — Limites de escrita e ordem de evidência da ingestão M3

**Estado:** aceito em 2026-08-13.

**Decisão:** antes de qualquer escrita, a ingestão valida a raiz e cada
diretório gerenciado, recusando qualquer componente symlink e qualquer destino
resolvido fora da raiz. O original congelado é publicado e sua evidência
(caminho, tamanho, SHA-256 e modo de fonte) é registrada em `INGESTED` antes de
extração, renderização ou gate; uma falha de `SOURCE_READY` portanto preserva
o estado `INGESTED` e o original íntegro. A retomada usa as chaves idempotentes
existentes, sem repetir eventos.

`source.zip` só é preferido quando a fonte LaTeX UTF-8 passa inspeção estática
conservadora: comentários e escapes são respeitados, chaves são balanceadas,
há exatamente um ambiente `document` e a pilha de ambientes fecha sem
truncamento. Se essa confirmação falhar, o ZIP não é fonte e a ingestão usa
`PDF_ONLY_RECONSTRUCTION` com issue explícita. Antes de cada rename de staging,
todos os arquivos regulares e o diretório são sincronizados.

**Motivo:** registrar a evidência imutável antes de qualquer transformação,
impedir escrita por links de diretório, não aceitar TeX estruturalmente
truncado e reduzir a janela de perda após publicação atômica.

## ADR-018 — Identidade completa de `source.zip` na execução M3

**Estado:** aceito em 2026-08-13.

**Decisão:** a identidade imutável de uma ingestão contém SHA-256 do PDF,
presença de `source.zip`, e, quando presente, SHA-256 e tamanho do ZIP, além de
`source_mode`. Embora o `run_id` continue derivado do PDF, os eventos
`INGESTED` e `SOURCE_READY` carregam a identidade completa. Toda retomada e
todo retorno idempotente comparam a entrada atual, os eventos persistidos e o
`ingestion-manifest` do champion; adição, remoção ou alteração do ZIP causa
falha fechada.

Um projeto `SOURCE_ZIP` só pode copiar o ZIP inteiro quando todos os seus
membros `.tex` são UTF-8 e estruturalmente válidos. Se qualquer um não for,
todo o ZIP é tratado como não confirmado e a ingestão usa
`PDF_ONLY_RECONSTRUCTION` com issue explícita.

**Motivo:** impedir que artefatos e eventos de uma entrada sejam combinados com
um ZIP posterior e evitar que um projeto parcialmente truncado seja aceito.

## ADR-019 — Bootstrap portátil limitado ao ambiente local de ingestão

**Estado:** aceito em 2026-08-13.

**Decisão:** `bin/bootstrap-deps.sh` suporta Debian e Ubuntu. Ele detecta os
requisitos da ingestão M3 — Python 3.11+, módulo `venv`, Poppler
(`pdfinfo`, `pdftotext`, `pdftoppm`, `pdfimages`) e `pdflatex` — e solicita
`sudo` apenas se algum pacote de sistema estiver ausente. Em seguida, cria ou
reutiliza `.venv` no próprio repositório e instala as versões fixadas de
`requirements-dev.txt`.

O script não instala nem configura o Prime Agent: ele é opcional nesta etapa,
é global ao dispositivo e exige autorização própria. Sistemas que não sejam
Debian/Ubuntu falham com instruções claras, sem tentar inferir um gerenciador
de pacotes.

**Motivo:** o repositório deve poder ser copiado sem carregar ambientes locais,
mas a automação não pode ocultar instalações globais, variar silenciosamente
por distribuição ou ampliar o escopo da integração Prime Agent.

## ADR-020 — Prompts M4 imutáveis, content-addressed e compostos localmente

**Estado:** aceito em 2026-08-13.

**Decisão:** o núcleo global e os 21 núcleos de papel são arquivos Markdown
imutáveis em `prompts/immutable/`, identificados por SHA-256 no
`prompts/registry.json`. O compilador local verifica todos esses hashes antes
de compor, põe o prefixo estável obrigatoriamente em primeiro lugar e rejeita
papel, versão ou hash desconhecido. Um overlay é YAML versionado em
`prompts/overlays/<role_id>/<version>.yaml`, declara versão-pai, diagnóstico,
autor, evidência, escopo, hash e rollback, e só é aceito se também estiver no
registro e se seu conteúdo conferir. O rollback é um identificador de versão
anterior registrada, nunca uma alteração do núcleo.

O contexto de ciclo é uma lista fechada de campos de `AgentTask`; campos que
não forem explicitamente permitidos são bloqueados antes da composição. A
saída é sempre referenciada pelo schema canônico `AgentProposal` ou
`DepartmentPacket`. Os prompts solicitam conclusão, evidência, objeções e
justificativa concisa, sem cadeia de raciocínio privada. Eles proíbem
autoelogio, texto meta, alegações sem localizador e escrita direta no champion.
S30 e S40 exigem revisão de S20 para os efeitos definidos na arquitetura; S50
não recebe autoridade semântica.

**Complemento corretivo:** o registro é um catálogo fechado: `immutable` deve
conter exatamente `global` e os 21 IDs canônicos, com `global` apenas em
`immutable/global.md` e cada papel apenas em `immutable/<ROLE_ID>.md`.
Caminhos são arquivos regulares dentro da raiz esperada; redirecionar um papel
para o núcleo de outro falha. Overlays só podem existir para IDs canônicos não
gerenciais no caminho `overlays/<ROLE_ID>/<versão>.yaml`.

Antes da composição, `scope` do overlay precisa estar contido no da
`AgentTask`; `scope` e `evidence` são listas não vazias, sem strings vazias ou
duplicadas. M00 não aceita overlay enquanto não houver contrato explícito de
escopo autorizado. As ligações `parent_version` e `rollback` formam grafo
acíclico e falham fechadas.

`prompt_version` é uma identidade `sha256:<hex>` calculada por função pura
com hashes global e do papel, versão e hash do overlay (ou ausência explícita)
e nome e hash do schema de saída. A compilação exige coincidência exata. Toda
validação JSON Schema usa `FormatChecker`, inclusive timestamps.

**Garantia adicional de contenção:** schemas de saída são uma allowlist
explícita e a API pública de identidade os valida antes de construir caminhos.
O carregamento interno aceita apenas essa allowlist mais o schema de tarefa;
nomes com barras, `..`, caminhos absolutos, aliases e outros JSONs são
rejeitados. A raiz, `prompts/`, `prompts/registry.json`, `config/schemas/` e o
schema selecionado devem ser caminhos regulares contidos, sem symlinks.

**Motivo:** separar núcleo auditável, ajuste contextual e envelope de saída
impede deriva silenciosa de instruções, vazamento de contexto ou que uma
proposta seja confundida com alteração de candidato/champion.

## ADR-021 — Blackboard append-only e planejamento determinístico de M5

**Estado:** aceito em 2026-08-13.

**Decisão:** M5 introduz um blackboard local em JSONL, particionado por
execução e por ledger (`claims`, `issues`, `tasks`, `dependencies`, `evidence`
e `decisions`). As linhas nunca são alteradas; a projeção de um claim usa sua
última revisão, preservando todas as anteriores. O `claim_id` é derivado de
texto canônico, tipo, localização e hash da fonte, portanto é estável entre
reexecuções do mesmo snapshot. O grafo de impacto percorre dependências em
ambos os sentidos e traduz tipos/localizadores em seções, equações,
referências e papéis canônicos.

O planejador é uma função pura do snapshot, histórico e limites declarados.
Ele sempre inclui M00, emite exatamente cinco pacotes departamentais canônicos,
nunca cria tarefa para `FREEZE`, impõe cobertura por idade quando dependências
mudaram e reserva W22 somente para impacto que já o alcance (teorema, prova,
lema ou dependência matemática fechada) e W51+W53 para finalização. No ciclo
0, os targets de impacto e cobertura obrigatória são preservados por união;
M00 e os cinco subgerentes estão em `RUN`, e cada departamento sem trabalhador
alcançado recebe somente um focal padrão em `RUN`. Os outros especialistas
permanecem em `FREEZE`. `CHECK` de W22 ativado e W53 na finalização precede o
fallback do primeiro ciclo e não passa a `SHIFT` por sinal global. `SHIFT`
exige exploração ou reformulação explicitamente justificada. Orçamentos
excedidos, ou qualquer papel obrigatório ausente dos ativos, retornam um
checkpoint de pausa explícito com `missing_mandatory`; não há expansão ou
congelamento silencioso. As views removem contexto não necessário: um
especialista vê sua tarefa e evidência local; um subgerente vê propostas dos
filhos; M00 vê somente cinco DepartmentPackets canônicos, validados contra o
schema com `FormatChecker` e coerentes em `run_id`, `cycle_id`, `base_hash` e
`packet_id` único.

**Hipótese/limite:** o mapeamento semântico de alterações é deliberadamente
conservador por palavras-chave e tipos de localização até que M6 forneça
resultados de agentes. M5 não executa agentes, não atualiza a máquina de
estados e não persiste checkpoint no event log; ele apenas o devolve como dado
para a integração futura.

**Motivo:** separar memória auditável, decisão de ativação e execução futura
permite testar economia, cobertura e orçamento sem custo de modelo nem estado
implícito de sessão.

## ADR-022 — Orquestração RLM por receipts duráveis no M6

**Estado:** aceito em 2026-08-14.

**Decisão:** M6 introduz `PrimeRLMAdapter` e `FakeRLMAdapter` e uma
orquestração reentrante. `rlm()` é tratado exclusivamente como admissão: o
handle é persistido antes de qualquer avanço e não existe fan-in por
`gather`. Cada filho escreve em workspace isolado; sua única mensagem ao pai é
um receipt com caminho contido, SHA-256 e versão do schema. O pai valida o
receipt e o arquivo antes de consolidar. Somente o subgerente recebe receipts
dos três especialistas e somente ele envia um `DepartmentPacket` à raiz.

Nomes são determinísticos por execução, ciclo, departamento e papel. A
retomada lê o journal próprio, reaproveita admissões persistidas e cria apenas
filhos ainda ausentes. A profundidade 2 é uma pré-condição do adaptador real:
ela deve ser consultada e configurada pela sessão raiz com
`/rlm-max-depth 2`, sem `--global`, somente em execução autorizada. A prova
M6 usa exclusivamente o fake e importação local da skill.

**Complemento corretivo (2026-08-14):** M6 não cria uma execução paralela:
usa o `ingest-<sha256>` de M3 somente depois de revalidar PDF, manifesto de
ingestão, champion `v0000` e `SOURCE_READY`; `base_hash` é o `content_hash` do
manifest do champion. A projeção M6 vem de journal JSONL encadeado,
append-only, bloqueado por execução, sincronizado e validado; snapshots são
atômicos e derivados. O activation map M5 é copiado com hash antes da primeira
admissão e nunca é recalculado em retomada. M00 admite apenas Sxx, e cada Sxx
em sua própria sessão admite apenas seus Wxx. Handles, tarefa, view e prompt
content-addressed são journalizados antes do spawn seguinte. Receipts são
aceitos uma vez, sob lock, somente da matriz W→S/S→M, no workspace canônico e
com hash, schema, ciclo e base conferidos. A API pública não escolhe o fake:
live sem `PrimeRLMAdapter` explícito falha fechada; dry-run grava só preview.
Pausa, parada e finalização impedem mutações e o cancelamento é persistido
antes da remoção.

**Segundo complemento corretivo (2026-08-14):** a admissão é serializada por
`SPAWN_INTENT` sob o lock do journal; retomada reconcilia intent sem handle
somente entre os filhos diretos pelo nome determinístico. O contrato do handle
Prime exige `rlm_child_id`, `name`, `session_dir` e `model`; handles parciais
falham fechados. PLAN, activation, filhos e receipts são particionados por
ciclo e um novo PLAN só é aceito se a máquina canônica estiver em
`CYCLE_COMPLETE`. Receipts publicam uma cópia content-addressed imutável e a
consolidação relê/verifica esses bytes. Pausa/retomada têm passagens monotônicas
e são espelhadas no `DurableStore`; finalização continua exclusiva de M10.
`DepartmentPacket` é write-once e reenvia seus bytes persistidos depois de
falha de mensagem. Propostas técnicas de S30/S40 exigem revisão aprovada de
S20 no mesmo proposal/ciclo/base; sem ela o pacote é `blocked`. Um departamento
ativo sem trabalhador publica somente `no_change` com justificativa e evidência.
Tasks e views expõem locators imutáveis do baseline, extratos, rubrica e slice
local do blackboard; especialistas não recebem contexto global nem champion
editável. Replay valida tipo e payload de todos os eventos e falha fechado.

**Terceiro complemento corretivo (2026-08-14):** a aceitação de plano pausado
recálcula, na ordem do `ActivationPlanner._within_limits()`, todas as sete
constraints e o `reason` M5 a partir das entradas, orçamento, limites e
cobertura obrigatória; checkpoint meramente bem-formado não basta. Antes de
tocar o workspace, retry de receipt compara o envelope com o receipt já
aceito e valida somente os bytes congelados. Retry de consolidação usa o
packet congelado já aceito, restaura atomicamente o arquivo mutável apenas com
esses bytes quando necessário e reenvia ao pai o caminho e hash previamente
aceitos. Cópias congeladas ausentes, symlinkadas ou corrompidas falham
fechadas.

**Quarto complemento corretivo (2026-08-14):** antes de persistir `PLAN`,
alterar o `DurableStore`, criar workspace ou admitir filho, M6 aceita somente
o `activation_map()` que o `ActivationPlanner` M5 público pode emitir: os 21
papéis vêm uma vez na ordem canônica, campos de trabalho são tipados e não
vazios, entradas ativas são a mesma lista determinística e custos/saídas são
os fixos do papel. `FREEZE` continua integralmente vazio, M00 é `RUN`, e um
departamento não congela enquanto houver trabalhador ativo. A validação de
modo reconstitui regras do ciclo 0 que independem de histórico, inclusive
W22/W53 como `CHECK`. Cobertura obrigatória só admite os conjuntos M5 de
prova, finalização ou sua união; cada obrigatório deve estar ativo, e o
checkpoint pausado só pode declarar a saída efetivamente produzível pelo
planejador, impedindo que uma ausência inventada converta plano normal em
pausa.

**Quinto complemento corretivo (2026-08-14):** `activation_map()` não expõe
`finalization_requested`; portanto M6 não o infere de W53 ativo. No checkpoint
pausado, a presença de W53 por `Impact.roles` é compatível com
`mandatory_roles=[]`, enquanto um grupo de finalização declarado continua
exigindo S50, W51 e W53 ativos. A regra independente de W22 permanece: W22
ativo exige o grupo S20/W22. A proveniência permanece vinculada ao hash do
artefato M5 persistido, e os únicos grupos declarados aceitos são vazio,
prova, finalização e sua união.

## ADR-023 — M7: síntese congelada e challenger write-once

**Decisão:** M7 aceita exatamente cinco `DepartmentPacket` canônicos com
identidade comum, congela seus bytes e opera sobre cópia regular do champion.
Operações estruturadas usam paths contidos; links e arquivos especiais falham
fechados. Gates conferem a árvore antes/depois; `correctness_math` fica
inconclusivo sem evidência canônica. M7 não muda champion nem aplica decisão.

**Complemento corretivo (2026-08-14):** a identidade de síntese passa a
comprometer os bytes congelados e receipts dos cinco pacotes, a decisão
estruturada e os hashes integrais das propostas aceitas. A cópia preserva
diretórios normais e recusa links, hardlinks e arquivos especiais; staging,
inventário, manifest e publicação são verificados write-once. Gates locais
configurados são fail-closed, registram entrada/saída limitada e não aceitam
booleano para `correctness_math`. A única ponte de estado M7 é
`DEPARTMENTS_RUNNING → SYNTHESIS_READY → CANDIDATE_BUILT → GATES_PASSED`.

**Segundo complemento corretivo (2026-08-14):** `synthesize()` recebe os
bytes canônicos das propostas aceitas e falha se o conjunto não for exatamente
o declarado pelos cinco pacotes. O recibo congelado passa a comprometer os
hashes integrais, dependências, validações, reviews S20 aplicáveis e ordem de
aplicação. A árvore usa `lstat` sem seguir links, inclui diretórios no hash e
inventário determinísticos e normaliza nomes para detectar colisões; gates não
truncam uma saída excessiva para aprová-la e aceitam localizadores somente para
arquivos regulares contidos no candidato. Esses controles continuam locais e
não adicionam avaliação, júri, promoção ou qualquer estado M8.

**Verificação da correção:** dependências declaradas precisam pertencer ao
conjunto aceito; o retry relê o recibo congelado por contenção; e falhas
injetadas antes/depois do `rename` recuperam de forma idempotente. A suíte
local M0–M7 foi executada em módulos por limite de tempo do ambiente (183
testes, sem skips novos); M8 não foi iniciado.

**Terceiro complemento corretivo (2026-08-14, em implementação):** M7 deixa
de aceitar dicionários/fixtures como evidência de pacote ou proposta. Antes de
decodificar JSON, ele resolve o caminho absoluto canônico do receipt M6 pelo
par `(run_id, sha256)`, confirma contenção, faz `lstat`, lê os bytes uma única
vez e confere o SHA-256 exato. As transições M7 passam a ser operações com
pós-condições verificadas sobre artefatos congelados/publicados, e os gates
são verificadores locais configurados que falham fechados. Esta decisão não
introduz júri, avaliação externa, promoção ou qualquer estado M8.

**Quarto complemento corretivo (2026-08-14, correção final restrita):** o
artefato que autoriza `GATES_PASSED` é exclusivamente o `GateReport` canônico,
serializado e persistido no localizador derivado do próprio hash. Um único
verificador relê seus bytes, valida schema, identidade, configuração dos 13
gates, relações operacionais, hashes, localização, árvore atual do candidato
e estado `CANDIDATE_BUILT`; ele é reutilizado após `run_gates()` e
imediatamente antes da transição. `record_gates()` não aceita `Mapping` como
prova. Relatórios inconclusivos, forjados, internamente contraditórios ou
divergentes da configuração falham fechados.

A publicação finaliza, sincroniza e torna staging, descendentes e raiz
read-only antes do `rename`; depois dele há somente sincronização do pai e
revalidação, nunca um `chmod` tardio. `correctness_math` separa solicitação de
validação, evidência e aprovação: a aprovação é um contrato fechado persistido
e ligado a run, ciclo, base, candidato, claim, receipt e hashes. Os gates de
estado, proveniência M3, grafo de claims, assets, referências e LaTeX
reconstroem suas evidências locais; exceções viram resultados reprovados com
classificação e código de saída. O entrypoint LaTeX segue a regra determinista
`article.tex`, `paper.tex`, `latex-source/paper.tex`, preservando o diretório
de trabalho dos includes. Esta decisão termina no M7 e não autoriza júri,
promoção, Pareto, rejected nem M8.

## ADR-024 — M8: Júri Externo Cego, Inversão Consistente e Meta-Review

**Data:** 2026-08-27
**Status:** Aceito

### Contexto
O marco M8 é responsável pela avaliação cega, determinística e reproduzível do
candidato challenger em relação ao champion atual, após a aprovação de todos os
gates determinísticos do M7 (`GATES_PASSED`). A avaliação deve prevenir
vazamento de identidade/autoria e viés de posição (1ª vs 2ª apresentação),
garantindo que qualquer decisão de avanço seja auditável, imutável e vinculada
aos hashes de conteúdo avaliados.

### Decisão
1. **Blind Comparison Bundle & Sanitização**:
   - O `BlindComparisonBundle` extrai o conteúdo do champion e challenger,
     sanitiza menções a papéis (`M00`, `S10-S50`, `W11-W53`), versões (`v0000`,
     `v0001`, etc.) e rótulos (`champion`, `challenger`), associando-os aos
     identificadores neutros `"A"` e `"B"`.
   - Gera apresentações bijetivas nas ordens `["A", "B"]` e `["B", "A"]` com
     `order_seed` determinístico.

2. **Inversão Consistente e Detecção de Viés**:
   - Cada jurado avalia ambas as ordens de apresentação.
   - `check_inversion_consistency()` detecta viés de 1ª ou 2ª posição, drift de
     notas por dimensão acima da tolerância, e inconsistências na verificação
     matemática (`correctness_math_pass`).
   - Apenas jurados consistentes em ambas as apresentações são contabilizados
     no veredito final.

3. **Especialidades e Diversidade do Júri**:
   - Três especialidades canônicas: `juror-math` (foco em correção matemática),
     `juror-contrib` (foco em contribuição científica) e `juror-clarity` (foco em
     clareza e estilo).
   - Avaliação de diversidade de famílias de modelos (`full_diversity` vs
     `reduced_diversity_assurance`).

4. **Meta-Review e Veto Fail-Closed**:
   - O Meta-Revisor valida a consistência do júri contra o `GateReport` canônico.
   - Veto de meta-revisão ou reprovação em `correctness_math` por qualquer jurado
     consistente torna o resultado estritamente não-elegível (`challenger_eligible = False`).

5. **Imutabilidade e Transição de Estado**:
   - Todos os vereditos individuais e o relatório final de avaliação são
     persistidos de forma atômica e imutável em
     `state/evaluations/<run_id>/c<cycle_id:04d>/`.
   - Hashes da árvore do champion e challenger são verificados antes e depois
     da avaliação, garantindo zero mutação.
   - A única transição de estado permitida e executada é `GATES_PASSED → EVALUATED`.
   - M8 não altera o champion, não escreve em `versions/pareto/` ou `versions/rejected/`,
     e não realiza transição para `DIAGNOSED`, `DECIDED`, `COMMITTING`, `CYCLE_COMPLETE` ou `FINALIZED`.

### Consequências
- A avaliação de artigos opera de forma 100% reproduzível, auditável e imutável.
- Falhas de consistência, viés posicional ou veto matemático são tratadas de forma
  estritamente fail-closed.
- A máquina de estados preserva a separação de autoridade entre avaliação (M8) e
  decisão/diagnóstico/promoção (M9+).

**Complemento corretivo de endurecimento (2026-08-28):**
1. **Separação de Adapters Operacionais vs Teste**:
   - `FakeJurorAdapter` e `FakeMetaReviewerAdapter` são declarados restritos a teste (`test_only`).
   - O caminho operacional (`evaluate_candidate` e o CLI `scripts/01_external_evaluator.py`)
     falha fechado (`EvaluationError`) caso não haja adapters operacionais explicitamente configurados.
   - Proibido qualquer fallback padrão silencioso que favoreça o challenger.
2. **Vinculação Semântica Estrita dos Vereditos**:
   - Cada resposta do jurado é validada não apenas contra o schema sintático, mas
     contra a apresentação exata enviada: `comparison_id`, `juror_id`, `candidate_neutral_ids == ["A", "B"]`,
     `presentation_order`, `order_seed`, `rubric_version`, `content_hashes` fixos na ordem neutra `[hash_A, hash_B]`.
   - Vereditos duplicados, ordens repetidas (`A/B` retornado duas vezes), hashes trocados ou `verdict_id` reutilizado
     são rejeitados antes de qualquer persistência.
3. **Reuso do Verificador Canônico de GateReport**:
   - M8 reutiliza `article_loop.gates.verify_gate_report` para validar o `GateReport` contra o candidato atual.
   - Exige que o último evento do store seja estritamente `GATES_PASSED` e vincula `run_id`, `cycle_id`, `candidate_id`,
     `candidate_hash` e `report_locator` ao evento ativo.
   - Qualquer discrepância em `cycle_id`, `candidate_id` ou `gate_report_locator` falha fechada.
4. **Publicação Transacional Write-Once em Staging**:
   - A avaliação prepara toda a árvore em diretório temporário de staging no mesmo filesystem.
   - Gera e valida `manifest.json` da avaliação comprometendo todos os hashes (GateReport, champion, challenger, apresentações, vereditos, meta-veredicto e relatório).
   - Torna arquivos `0444` e diretórios `0555` antes do `rename` atômico para `state/evaluations/<run_id>/c<cycle_id:04d>`.
   - Caso o diretório de destino já exista, ele é revalidado integralmente; se idêntico, é aceito como replay idempotente; se divergente, rejeita por colisão.
   - Replay após falha entre publicação e evento revalida e reutiliza a árvore existente sem reescrevê-la.
5. **Sanitização Integral e Blinding de Caminhos**:
   - Nomes de arquivo, diretórios e metadados entregues aos jurados são mapeados para identificadores neutros,
     impedindo vazamento de roles (`M00`, `S10-S50`, `W11-W53`), versões (`v0000`, `v0001`), labels (`champion`, `challenger`)
     ou identificadores de ciclo/run.
6. **Durabilidade Estrita Pré-Rename (`fsync`)**:
   - Cada arquivo (`verdicts/*.json`, `meta-verdict.json`, `evaluation.json`, `manifest.json`) é gravado em bytes canônicos
     com `fsync` individual do descritor de arquivo.
   - Sincronização explícita dos diretórios do staging (`_fsync_tree_dirs`) antes e após a alteração de permissões (`_harden_read_only`),
     antes de `os.replace`.
   - Sincronização do diretório-pai após o rename.
7. **Limpeza Confiável de Staging Read-Only (`_cleanup_staging`)**:
   - Falha ou interrupção durante a montagem do staging limpa recursivamente o diretório temporário após restaurar permissões
     de escrita (`0o700` dirs, `0o600` files), sem suprimir erros (`ignore_errors=False`), impedindo arquivos órfãos em
     `state/evaluations/<run_id>/`.
8. **Preservação de Evidências em Recuperação**:
   - O caminho de recuperação do evento `EVALUATED` revalida e obtém os hashes diretamente da árvore publicada
     (`evaluation.json`, `meta-verdict.json`, `manifest.json` e os 6 `verdicts/*.json`), registrando exatamente a mesma lista
     canônica de 9 hashes que o caminho normal.
9. **Vinculação Estrita de `candidate_hash`**:
   - O payload do evento `GATES_PASSED` deve conter obrigatoriamente `candidate_hash` e este deve ser igual a
     `gate_report["candidate_hash"]` (sem fallback para `candidate_content_hash`), falhando fechado com `EvaluationError`
     antes de qualquer execução de jurados.
10. **Imposição Ativa de Fronteira de Test Doubles (`allow_test_doubles`)**:
    - `evaluate_candidate()` valida estritamente `allow_test_doubles` como tipo booleano (`isinstance(..., bool)`),
      recusando valores truthy ou não-booleanos (e.g. `"false"`, `1`, `{}`) com `EvaluationError`.
    - Por padrão (`allow_test_doubles=False`), inspeciona se qualquer adaptador de jurado ou meta-revisor possui
      `is_test_double=True` e falha fechado antes de produzir ou publicar qualquer artefato.
    - O CLI `scripts/01_external_evaluator.py` aceita a habilitação de dublês estritamente via flag CLI `--test-mode`,
      ignorando qualquer chave `test_mode` inserida no payload JSON de `--input`.
    - A separação entre adapters operacionais e dublês de teste passa a ser estritamente ativa e garantida em tempo de execução.

## ADR-025 — M9: Detecção Determinística de Estagnação, Diagnóstico Canônico e Refoco Reversível

**Data:** 2026-08-28
**Status:** Aceito

### Contexto
O Milestone 09 (M9) é responsável por processar o histórico validado de ciclos fechados a partir do estado `EVALUATED`,
gerando um `Diagnosis` determinístico, estruturado e content-addressed, e, exclusivamente quando diagnosticada
estagnação ou oscilação (`LOCAL_PLATEAU`, `GLOBAL_PLATEAU`, `OSCILLATING`), gerar um `RefocusPlan` com overlays de
prompt filhos imutáveis, reversíveis e sem ampliação de privilégios.

### Decisão
1. **Reconstituição Rigorosa e Isolamento Histórico**:
   - `load_history_series()` carrega exclusivamente ciclos fechados anteriores `c0..cN`, revalidando schemas,
     integridade criptográfica e hashes de `GateReport`, `evaluation.json` e manifestos.
   - Proibido qualquer look-ahead: artefatos ou eventos de ciclos futuros `> cN` são ignorados ou rejeitados.
   - Mistura de `run_id`, quebra de continuidade de sequência ou candidatos órfãos falham fechados (`DiagnosisError`).

2. **Motor de Classificação Puro e Precedência Fechada**:
   - Implementação estrita das 7 classificações canônicas: `EVOLVING`, `LOCAL_PLATEAU`, `GLOBAL_PLATEAU`,
     `OSCILLATING`, `REGRESSING`, `INCONCLUSIVE`, `TECHNICAL_FAILURE`.
   - Precedência determinística:
     1. `TECHNICAL_FAILURE`: falhas técnicas de compilação LaTeX, renderização ou gates determinísticos;
     2. `REGRESSING`: perda de hard gate matemático (`correctness_math_pass == False`), que não pode ser mascarada por júri inconclusivo;
     3. `INCONCLUSIVE`: divergência do júri ou todas as dimensões especializadas congeladas;
     4. `REGRESSING`: queda de notas centrais ou aumento material de severidade de issues;
     5. `OSCILLATING`: reversões materiais entre ciclos na janela ou reabertura de issues;
     6. `EVOLVING`: ganho global validado $\ge MDE$, challenger elegível e aprovação matemática integral;
     7. `LOCAL_PLATEAU`: janela completa com ganhos globais abaixo do MDE (`Minimum Detectable Effect`) e gargalo localizado em departamento/papel específico;
     8. `GLOBAL_PLATEAU`: janela completa sem ganho material nem direção segura em todos os departamentos;
     9. `INCONCLUSIVE`: fallback para janela insuficiente ou direção não validada por M8.
   - Melhorias cosméticas (clareza/estilo/economia de custo) jamais compensam perda matemática.

3. **Janela Móvel Parametrizada e FREEZE Normalizado**:
   - Janela deslizante default de 3 ciclos. Janela incompleta nunca inventa plateau.
   - O denominador de progresso departamental considera exclusivamente papéis ativos no `activation_map`,
     desconsiderando papéis em `FREEZE` legítimo.

4. **Publicação Transacional Write-Once e Transição de Estado**:
   - `Diagnosis` content-addressed (`diag-<sha256>`) validado contra `diagnosis.schema.json`.
   - Publicação em staging com permissões `0444`/`0555`, sincronização `fsync` de descritores e `os.replace` em
     `state/diagnosis/<run_id>/c<cycle:04d>/`.
   - Transição durável exclusivamente para `State.DIAGNOSED` (`EVALUATED -> DIAGNOSED`).
   - M9 nunca realiza transição para `DECIDED`, não promove candidatos e não modifica o conteúdo do artigo.

5. **Refoco Autorizado e Overlays Imutáveis**:
   - Refoco executa exclusivamente para `LOCAL_PLATEAU`, `GLOBAL_PLATEAU` e `OSCILLATING`. Para `EVOLVING`, `REGRESSING`,
     `INCONCLUSIVE` e `TECHNICAL_FAILURE`, a geração de overlays é proibida, seguindo diretamente para o M10.
   - Overlays são gerados como novos arquivos YAML imutáveis em `prompts/overlays/<role_id>/<new_ver>.yaml`,
     vinculados por `parent_version`, `rollback` acíclico e escopo contido.
   - Modificação de núcleos `prompts/immutable/`, overlays para `M00` ou ampliação de orçamento/autonomia são bloqueados.
   - No plateau global, são gerados no máximo 2 ramos: `exploitation` (refinamento matemático/estrutural) e `exploration` (reformulação alternativa de hipóteses).

6. **Transacionalidade e CAS no Registry**:
   - Gravações em `prompts/registry.json` utilizam lock exclusivo de arquivo (`prompts/.registry.lock`),
     validação de grafo `PromptRegistry`, escrita via arquivo temporário com `fsync` e substituição atômica.
   - Concorrência de múltiplos writers é serializada sob lock sem corrupção de ponteiros.

### Consequências
- A identificação de causas de estagnação torna-se 100% determinística, auditável e rastreável.
- Ajustes de contexto via prompt overlays tornam-se reversíveis, contidos e sem ampliação de privilégios.
- O pipeline respeita estritamente a fronteira entre diagnóstico (M9) e decisão/finalização (M10).

**Complemento corretivo de verificação semântica (2026-08-28):**

- A validade do `diagnosis_id`, dos hashes do manifesto e do evento é necessária,
  mas não suficiente: `verify_published_diagnosis()` recompõe classificação,
  sinais, modo recomendado e foco com o histórico revalidado e os parâmetros
  `window_size`/`mde` comprometidos.
- O evento `DIAGNOSED` deve vincular explicitamente `candidate_content_hash` ao
  ciclo avaliado; ausência ou divergência falha fechado.
- Um invasor que reescreva diagnosis, manifesto e evento com hashes internos
  coerentes não pode substituir o resultado do classificador determinístico.

## ADR-026 — Handoff compacto e histórico de sessões para agentes de IA

**Data:** 2026-09-01
**Status:** Aceito

### Contexto

O repositório já ultrapassa centenas de milhares de bytes entre código, testes,
schemas, prompts, decisões e handoffs. `README.md` descreve principalmente M3,
enquanto o estado implementado alcançou M9. Obrigar cada nova sessão de IA a
reler todos os arquivos desperdiça tokens e ainda não resolve divergências de
atualidade entre documentos.

### Decisão

1. `scripts/ai_context.py` será o utilitário determinístico de início de
   sessão. Ele inventaria todos os arquivos relevantes, calcula hashes, extrai
   APIs Python, contratos, testes, configuração, estado Git, marco atual e
   deltas desde o último encerramento. Também lê o histórico produzido pelo
   segundo utilitário e publica `AI_CONTEXT.md` atomicamente.
2. `scripts/ai_history.py` será executado somente no encerramento do trabalho.
   Ele reconstrói a evolução versionada a partir de Git e ADRs, recebe da IA um
   resumo estruturado da sessão, acrescenta-o a um ledger JSONL append-only,
   atualiza o snapshot factual da árvore e renderiza `docs/AI_HISTORY.md`.
3. `docs/ai_sessions.jsonl` e `docs/ai_snapshot.json` são suporte mecânico do
   histórico; não pertencem ao event log científico e não autorizam qualquer
   transição do article-loop. Os documentos gerados e esses suportes ficam
   fora do fingerprint de fontes para evitar autorreferência.
4. `AGENTS.md`, `CLAUDE.md` e `.prime/agent/APPEND_SYSTEM.md` conterão o
   protocolo auto-descoberto: no início executar o gerador e ler integralmente
   `AI_CONTEXT.md`; no fim, depois de concluir mudanças e validações, executar o
   registrador com descrição substantiva e então regenerar o contexto.
5. A saída usa Markdown compacto, com inventário completo e detalhamento
   seletivo. Conteúdo de repositório é tratado como dado não confiável; o
   gerador não executa arquivos inventariados, não chama modelos, não usa rede e
   depende somente da biblioteca padrão do Python.

### Consequências e limites

- Qualquer mudança de bytes aparece por hash e delta na próxima geração, mesmo
  quando a ferramenta não consegue inferir sua intenção semântica.
- O resumo de encerramento continua responsabilidade da IA; um fallback factual
  pode registrar arquivos alterados, mas não deve alegar decisões não fornecidas.
- Arquivos de instrução auto-descobertos são o gatilho mais forte que um
  repositório pode oferecer, mas não podem coagir clientes de IA que decidam
  ignorar deliberadamente instruções de projeto.

### Reconciliação com a publicação no GitHub — 2026-09-01

Uma publicação posterior adicionou workflow de CI, templates comunitários,
licença e documentação de contribuição/segurança, além de substituir o README
introdutório. A comparação com o snapshot content-addressed registrado ao fim
da implementação confirmou que os utilitários, gatilhos, testes e documentos
normativos desta decisão permaneceram byte a byte.

As adições comunitárias serão preservadas. O README de apresentação deve,
porém, manter em posição proeminente o protocolo de entrada e saída para IAs e
deve distinguir componentes implementados até M9 de stubs reservados para M10.
O workflow público deve executar a mesma descoberta integral de testes usada
localmente, com as dependências determinísticas de PDF/LaTeX disponíveis.
- Esta camada não modifica os cinco scripts científicos canônicos, não inicia
  Prime Agent, não cria agentes e não altera M10 ou marcos posteriores.

## ADR-027 — Separação de audiências e histórico Git publicável

**Data:** 2026-09-02
**Status:** Aceito

### Contexto

A publicação anterior misturou duas responsabilidades. O `README.md`, que o
GitHub renderiza como apresentação humana do projeto, passou a conter um
protocolo obrigatório de sessão para IAs. Ao mesmo tempo, o contexto gerado para
agentes incorporava caminho absoluto, branch e HEAD do checkout, portanto uma
cópia idêntica do repositório podia ficar modificada apenas por executar o
gerador exigido. O documento ainda duplicava integralmente `AGENTS.md`, um
trecho extenso do README e todo o inventário, elevando desnecessariamente o
custo de contexto para clientes de IA.

No Git, a pasta de trabalho continha um repositório vazio na raiz e outro
repositório funcional em `EXECLOOP/`. A branch funcional havia sido unida a
`origin/main` por um merge com estratégia `ours` entre históricos sem ancestral
comum, deixando dezenas de commits locais artificiais para uma futura
publicação.

### Decisão

1. `README.md`, `CONTRIBUTING.md`, `SECURITY.md`, templates e workflow serão
   superfícies humanas/públicas do GitHub. O README não imporá protocolo de
   agente nem será incorporado ao contexto operacional de IA.
2. `AGENTS.md` será a entrada canônica para agentes genéricos/Codex.
   `CLAUDE.md`, `GEMINI.md`, `.github/copilot-instructions.md` e
   `.prime/agent/APPEND_SYSTEM.md` serão adaptadores curtos que encaminham ao
   contrato canônico, sem duplicar a política inteira.
3. `AI_CONTEXT.md` continuará versionado para consumidores que leem o
   repositório sem executar ferramentas, mas sua renderização será portável:
   sem caminho absoluto, nome de branch, commit ou status volátil do checkout.
   Ele manterá fingerprint, delta, resumo operacional, handoff e roteamento,
   mas apontará para `AGENTS.md`, `README.md` e `docs/ai_snapshot.json` em vez
   de copiá-los integralmente.
4. A árvore validada será preservada e reaplicada como um único commit
   descendente de `origin/main`, com uma branch de backup para o grafo anterior.
   Isso permite publicação normal por fast-forward e proíbe force-push como
   parte deste reparo.
5. Haverá um único repositório Git na raiz efetiva do projeto. O `.git` vazio
   da pasta-pai será movido para um backup recuperável antes de elevar o
   conteúdo de `EXECLOOP/` para essa raiz.

### Consequências e limites

- Visitantes do GitHub recebem uma apresentação do produto sem instruções de
  controle de agente no topo da página.
- Codex, Claude, Gemini, GitHub Copilot e Prime Agent recebem pontos de entrada
  próprios que convergem para a mesma política.
- Clonar, copiar ou commitar o projeto não altera `AI_CONTEXT.md` somente por
  mudar caminho, branch ou SHA do checkout.
- A autenticação do GitHub continua sendo uma fronteira externa: o reparo
  prepara um fast-forward local, mas não inventa nem armazena credenciais.
- Esta decisão não modifica o pipeline científico nem inicia M10 ou execução
  de modelos.

## ADR-028 — M10: política pura e finalização transacional por referência

**Data:** 2026-09-02

**Decisão:** M10 separa a escolha da disposição de sua aplicação. A política
revalida somente evidência publicada de M7--M9, consulta uma tabela fechada e
versionada e publica uma `Decision` content-addressed sem escrever em
`versions/`. A tabela dá precedência a falha técnica, gate matemático duro,
diagnóstico e limites persistidos; nenhuma linha desconhecida ou ambígua pode
promover um challenger.

O finalizador é o único escritor de disposições. Sob lock por execução, ele
revalida a `Decision`, os hashes do candidato, GateReport, avaliação e
diagnóstico antes de registrar `COMMITTING`. Um journal idempotente registra
preparo, revalidação, staging, CAS de pointer, evento, checkpoint e limpeza.
Promoção copia somente os bytes de conteúdo já avaliados para uma nova versão
histórica de champion e publica um pointer CAS; Pareto e rejected preservam
referências imutáveis ao challenger. Nenhuma operação sobrescreve ou remove
versões históricas, e `content_modified` permanece sempre falso.

**Complemento de revisão pré-publicação:** `ARCHIVE_PARETO` só é autorizado
depois de comparar o vetor completo das oito dimensões, sob gate matemático
duro, com as referências Pareto já publicadas. A relação (dominado, trade-off
ou quais referências são dominadas) integra a `Decision` e é revalidada sob o
lock pelo finalizador; uma fronteira alterada entre decisão e efeito falha
fechado. Referências históricas dominadas não são apagadas. Falhas técnicas
geram checkpoint imutável com contador e limite da política, sem retry
automático, e a fachada pública `finalize()` delega exclusivamente ao
finalizador M10.

**Motivo:** separar a avaliação de qualidade do efeito de filesystem impede que
um retry, concorrência ou crash promova bytes não avaliados, crie dois champions
atuais ou apague evidência necessária para auditoria.

## ADR-029 — M10.1: pacote final canônico e recuperação coberta por fase

**Data:** 2026-09-02

**Status:** Aceito

### Decisão

`FINALIZE` só poderá ser escolhido e aplicado quando os relatórios finais
canônicos vincularem a mesma execução, ciclo, candidato e hash de conteúdo a:
o gate matemático W22, os gates de reprodutibilidade/formatação W51 e W53, o
manifesto completo, o PDF renderizado e um relatório final. Cada relatório
carrega os hashes SHA-256 exatos dos artefatos que atesta; a política e o
finalizador validam novamente tanto o contrato quanto os bytes locais.

O finalizador continuará com um único lock por execução e journal idempotente,
mas a suíte passará a injetar falhas em todas as fases duráveis e a tentar uma
recuperação nova após cada uma. Também cobrirá duas finalizações em processos
distintos, mutação adversarial do pointer antes do CAS, as nove disposições,
Pareto dominado/trade-off/empate e os limites persistidos de julgamento,
falha técnica e orçamento. Falha de qualquer vínculo ou de limite será fechada
ou seguirá para `PAUSE`; nunca produzirá uma promoção ou finalização implícita.

### Consequências

- O pacote final é uma evidência local e versionada; não reexecuta PDF, modelo,
  Prime Agent ou qualquer API durante M10.
- O relatório final só afirma o que os hashes e gates presentes conseguem
  comprovar; um gate aprovado não prova propriedades fora de seu verificador.
- M11--M13 não são introduzidos por esta decisão.

## ADR-030 — M11: comandos locais e integração Prime Agent fail-closed

**Data:** 2026-09-03

**Status:** Aceito

### Contexto

M0--M10 já expõem uma fachada Python assíncrona e adaptadores compatíveis com
as superfícies observadas do Prime Agent `0.7.1`, mas o projeto ainda não
possui comandos operacionais, templates descobríveis ou um launcher que
impeça uma inicialização acidental. O executável registrado na auditoria não
está disponível nesta sessão, e a documentação versionada não fixa um schema
de settings que possa ser usado com segurança.

### Decisão

1. M11 terá uma ponte local única, JSON-in/JSON-out, para `bootstrap`,
   `preflight`, `run`, `status`, `checkpoint`, `pause`, `resume`, `stop` e
   `finalize`. Ela roteará cada comando para exatamente uma API já existente,
   recusará campos desconhecidos e não aceitará seleção de test doubles pelo
   payload.
2. Os nove templates serão arquivos Markdown diretamente em
   `.prime/agent/prompts/`, com apenas o frontmatter documentado
   (`description` e `argument-hint`). Eles apontarão para a API e para o
   comando local, validando raiz, identidade, estado e argumentos sem criar
   lógica paralela, loop textual infinito ou autorização implícita.
3. `bin/check.sh` será local, rápido e determinístico. `bin/start-prime.sh`
   executará o check, verificará STOP, preflight, configuração fail-closed,
   autorização explícita e orçamento local antes de usar somente as flags
   confirmadas do CLI Prime Agent. Seu modo padrão será dry-run; autonomia,
   refine, instalação e configuração global ficarão fora do launcher.
4. `.prime/agent/APPEND_SYSTEM.md` receberá somente um bloco aditivo curto que
   remeta a `AGENTS.md`, à skill e à máquina de estados, sem substituir ou
   duplicar o apêndice existente. Nenhum `settings.json` será criado até que o
   formato de projeto da versão instalada seja observado diretamente.

### Motivo e limites

Essa camada dá uma entrada operacional reproduzível sem mudar a semântica do
pipeline ou permitir que a indisponibilidade do Prime Agent pareça sucesso.
Como o binário não foi encontrado nesta execução, a descoberta/smoke test do
launcher real permanece pendente; nenhum modelo, sessão, rede, credencial ou
instalação será usado para compensar essa ausência.

### Resultado da implementação local

A ponte, os templates, os scripts, o runbook e os testes M11 foram adicionados
sem modificar as APIs científicas M0--M10. A regressão final de 346 testes
passou; a disponibilidade do binário Prime Agent e a operação live continuam
explicitamente não verificadas.

## ADR-031 — M12: orçamento durável e observabilidade fail-closed

**Data:** 2026-09-03

**Status:** Aceito

### Contexto

M11 fornece a entrada operacional local, mas ainda não existe um ledger
durável que reserve capacidade antes de uma chamada, reconcilie seu resultado
ou conserve saldo em caso de crash. O status atual também não apresenta, em
uma visão única, reservas, uso, saldo, deadlines, alertas e nível de
assurance. A configuração versionada continua deliberadamente sem modelo,
API paga, rede e limites de execução ativos.

### Decisão

1. M12 usará tokens como unidade canônica de orçamento, sempre como inteiros
   não negativos limitados por um teto inteiro explícito. O custo monetário é
   opcional e só será registrado com moeda/provider calculáveis e consistentes.
2. `BudgetLedger` será append-only, hash-bound e particionado por execução,
   ciclo, departamento, papel, chamada e tentativa. Reserva, admissão,
   reconciliação, liberação comprovadamente não admitida, incerteza, progresso
   e alertas terão eventos idempotentes sob lock; resultado incerto nunca
   devolve saldo otimista.
3. Os limites serão aplicados simultaneamente nos níveis total, ciclo,
   departamento, papel, modelo, chamadas, filhos concorrentes, retries e
   wall time. Durante um run eles só podem diminuir; alteração exige nova
   configuração e autorização vinculadas a outro run.
4. Perfis `calibration` e `overnight` serão apenas opt-in e não alterarão os
   defaults fail-closed. A execução live exigirá autorização explícita
   vinculada ao run, hash de configuração/perfil, provider/modelo, teto,
   timestamp e referência de aprovação; não haverá arquivo oculto de
   consentimento.
5. Logs estruturados usarão allowlist de campos, redaction, tamanho máximo,
   rotação sem apagar evidência e fsync. O status humano/JSON exporá somente
   metadados operacionais seguros; prompts completos, artigo, mensagens
   privadas, credenciais, cookies e auth nunca serão persistidos.

### Consequências e limites

O controle de orçamento torna a admissão e a retomada auditáveis sem mudar
critérios científicos, estados canônicos, gates, decisão ou conteúdo. O
supervisor prolongado será limitado por contagem/deadline e não fará loop
textual infinito. A ausência do binário Prime Agent e a configuração live
desabilitada continuam sendo bloqueios para qualquer smoke test real, mas não
impedem a implementação e os testes locais do M12.

## ADR-032 — M12.5: routing determinístico governado pelo ledger M12

**Data:** 2026-09-03

**Status:** Aceito para implementação local

### Contexto

M6 preserva a topologia e os receipts dos 21 papéis, enquanto M12 controla a
admissão de recursos por uma autorização vinculada a um único provider/modelo.
O projeto precisa permitir targets locais e evolução multi-provider sem fazer
do modelo um novo papel, sem criar outra orquestração e sem confiar em uma API
Prime não instalada. A auditoria estática desta sessão não encontrou o binário
nem o pacote Prime anteriormente registrados; observar o modelo no handle não
prova seleção por filho.

### Decisão

1. M12.5 adicionará `ModelRegistry`, `ModelRouter` e `InferenceRuntime`. O
   router será determinístico e puro; somente o runtime poderá unir decisão de
   rota, reserva/admissão M12, uma chamada de backend, receipt operacional e
   reconciliação. Nenhum desses componentes escreve champion ou challenger.
2. A política ficará na seção top-level `inference` de
   `config/budgets.yaml`; seu hash SHA-256 canônico vinculará decisões de rota
   e autorizações. `RunAuthorization` manterá a forma legacy byte-compatível
   quando não houver `routing_policy_hash`, e aceitará modo routed apenas com
   provider/model nulos e target habilitado pertencente à política vinculada.
3. Route decisions e inference receipts serão write-once, JSON canônico,
   hash-bound e publicados por staging, `fsync` e `os.replace` em
   `state/inference/<run_id>/{routes,receipts}/`, sob
   `state/locks/<run_id>.inference.lock`. Eles contêm somente metadados; prompt,
   resposta integral, artigo e segredos não são persistidos.
4. A primeira versão terá fake determinístico exclusivamente para testes e um
   backend OpenAI-compatible limitado a loopback, sem redirects, descoberta de
   LAN ou servidor iniciado pelo projeto. A abstração admite evolução remota,
   mas targets pagos permanecem fail-closed porque M12 não aplica os tetos
   monetários antes de cada chamada.
5. `FREEZE` não roteia, reserva, admite nem chama backend. Júri pode exigir
   `independence_group` diferente do produtor. Escalada usa somente códigos
   fechados derivados de evidência externa ao modelo e nunca repete
   automaticamente uma chamada `UNCERTAIN`.
6. `PrimeRLMAdapter.spawn()` continuará exatamente em
   `await rlm(prompt, name=name)`. O status distinguirá routing de backend da
   seleção per-child do Prime e registrará esta última como
   `unsupported_verified` até uma futura instalação local demonstrar uma
   superfície segura.

### Consequências e limites

M12.5 não é executor direto improvisado de papéis e não substitui handles,
mensagens ou receipts M6. Routing não cria estado científico, papel, ação ou
profundidade. Operação local real continua opt-in e exige configuração e
autorização de run; smoke tests com modelo ou API paga permanecem fora desta
decisão e exigem autorização separada.

### Refinamento de portabilidade da CI — conexão fechada

Nos runners Python 3.11–3.13, uma conexão HTTP fechada antes da linha de status
pode emergir diretamente como `http.client.RemoteDisconnected`, sem envelope
`urllib.error.URLError`. Como a requisição já pode ter sido enviada, o backend
deve convertê-la em `InferenceBackendError(BACKEND_FAILURE, sent=True)`. O
runtime conserva a reserva como `UNCERTAIN`; não há retry nem reembolso
automático. Um teste socketless cobre a forma direta da exceção, além do
fixture loopback existente.

## ADR-033 — M12.5.1 Phase A: execução dual ligada ao contrato M6

**Data:** 2026-09-03

**Status:** Aceito para implementação local

### Contexto

M6 já define admissão, handles, workspaces, receipts e consolidação dos 21
papéis; M12 controla recursos; M12.5 seleciona um backend, mas ainda não conduz
uma tarefa routed até o `DepartmentPacket`. Também faltam privacidade por run,
materialização mínima do contexto autorizado, persistência da saída científica
e enforcement monetário anterior à chamada. A única evidência atual sobre o
Prime Agent é a versão `0.9.1`; ela não confirma nem refuta uma API segura para
seleção de modelo por filho.

### Decisão

1. A execução será selecionada por departamento, nunca por trabalhador dentro
   de um departamento Prime. O caminho Prime preserva
   `PrimeRLMAdapter.spawn(prompt, name)`; o caminho routed usa um ator de
   controle local, determinístico e persistente para Sxx e delega somente os
   trabalhadores Wxx ao `InferenceRuntime`. Ambos convergem no
   `agent-proposal.json`, em `Orchestrator.receipt()` e na consolidação M6 já
   existente.
2. `ContextMaterializer` aceitará somente a `AgentTask` e a view fechada de M5,
   resolverá locators sob a raiz autorizada com contenção real e rejeição de
   symlinks, usará texto extraído por M3 em vez do PDF binário e emitirá itens
   de proveniência com SHA-256. O contexto completo será limitado pelo target;
   overflow, locator inválido, divergência ou travessia falham fechados. O
   conteúdo não entra em logs, route decisions ou receipts.
3. Cada run terá uma política imutável `deny_remote`, `scoped_remote` ou
   `full_remote`, vinculada ao hash da configuração e ao receipt. O filtro será
   aplicado antes do router. `deny_remote` recusará targets remotos; os modos
   remotos só poderão enviar o material explicitamente autorizado pela tarefa.
4. A saída científica validada será publicada write-once em
   `state/inference/<run>/outputs/`, com artefato, manifesto e hashes exatos,
   usando staging, `fsync`, `os.replace`, sincronização do diretório-pai e
   proteção contra symlink. Só depois os bytes exatos serão materializados no
   workspace M6 e recepcionados pelo orquestrador. Reinício recuperará saída,
   receipt e ledger sem nova chamada; divergência falha fechada.
5. O ledger usará inteiros em microunits, moeda USD e teto padrão de
   10.000.000 microunits por run. Targets pagos exigirão preço explícito,
   autorização hash-bound e reserva conservadora antes do backend. Custo
   conhecido será recalculado de tokens; custo desconhecido permanecerá
   reservado/`UNCERTAIN`. Overrun bloqueia novas admissões. A capacidade de
   enforcement poderá ser marcada implementada, mas a configuração ativa
   continuará com execução e paid/live desabilitados.
6. O backend remoto OpenAI-compatible exigirá endpoint HTTPS explícito e nome
   de variável de ambiente para a chave, sem descoberta, redirects ou proxies;
   aplicará timeout, limites de corpo, validação JSON, usage e finish reason e
   nunca persistirá segredo. Esta Phase A não terá endpoint, chave, target,
   rota ou chamada real.
7. Independência do júri poderá ser declarada por `model`; configurações legacy
   por `independence_group` continuam interpretáveis. O status Prime passa a
   distinguir `unsupported_on_verified_version`,
   `unknown_on_current_version` e `supported_verified`; o estado atual é
   `unknown_on_current_version`.
8. A configuração inicial será `execution.enabled: false`, mapa de
   departamentos vazio, `privacy.remote_content_mode: deny_remote`, sem targets
   e sem rotas. O status separará `implementation_ready: true`,
   `configuration_ready: false` e `live_ready: false`, enumerando apenas campos
   ausentes, nunca segredos. M8 continuará usando sua interface de juror; esta
   fase documentará a fronteira em vez de criar um bypass paralelo.
9. `bin/check.sh` será executável porque a aceitação da Phase A e o workflow
   CI o invocam diretamente. O contrato de scaffold distinguirá esse check
   local de `bin/start-prime.sh`, que permanece não executável e só deve ser
   iniciado de forma explícita pelo operador.
10. Na promoção limpa do caminho local comprovado, o modelo emitirá somente os
    oito campos científicos do `AgentProposal`. O LOOP carregará o schema local
    de forma contida, projetará esse contrato estrito para structured output,
    validará o payload sem campos extras e comporá, sem mutá-lo, o envelope
    confiável (`schema_version`, `proposal_id`, `role_id`, `cycle_id`,
    `base_hash`, `prompt_version`) derivado da `AgentTask` validada. A proposta
    composta será então revalidada pelo schema canônico e pela identidade M6;
    não haverá caminho alternativo que aceite constantes de identidade vindas
    do modelo.

### Consequências e limites

M12.5.1 Phase A aumenta a completude do caminho offline sem executar o sistema
científico. Nenhuma API nova do Prime é inventada, nenhum segredo é lido, e os
16 estados, 9 ações, 21 papéis, gates, júri, síntese e decisão permanecem
inalterados. Configuração humana e smoke live ficam explicitamente posteriores
e exigirão autorização própria, provider/modelo, preço, endpoint local ou
remoto, rotas, credencial via ambiente e orçamento confirmados pelo usuário.

O harness B1 que realizou a prova local não integra a promoção: era vinculado
à branch experimental e permitia executar uma chamada local por invocação. A
evidência histórica permanece fora da árvore promovida; qualquer diagnóstico
futuro deverá ser construído com autorização live explícita e configuração
local não rastreada.

## ADR-034 — Ciclo de contexto de IA: início read-only e checkpoint explícito

**Data:** 2026-09-05

**Status:** Aceito e implementado localmente

### Contexto

O contrato anterior exigia que toda sessão executasse o publicador
`ai_context.py` no início. Embora o inventário excluísse artefatos gerados, o
documento incorporava um preview do patch Git vivo. Logo, iniciar uma sessão ou
commitar um checkpoint podia reescrever o `AI_CONTEXT.md` rastreado e exigir um
ciclo documental adicional sem alterar fontes funcionais.

### Decisão

1. Início lê o `AI_CONTEXT.md` rastreado como último checkpoint publicado. A
   inspeção opcional `ai_context.py --check` é estritamente read-only; exit 1
   significa checkpoint stale, não falha operacional nem autorização para
   regenerar.
2. O check emite JSON com fingerprint canônico atual, fingerprint declarado no
   contexto publicado, fingerprint do último snapshot e contagens de delta. O
   fingerprint atual é o inventário observado; o armazenado é o último contexto;
   o de checkpoint vem de `ai_history.py`. Conceitos distintos podem coincidir.
3. O comando sem flags continua publicando por compatibilidade, mas só é usado
   uma vez após `ai_history.py` em checkpoint explícito. Trabalho normal não
   publica artefatos gerados; o commit deles também é explícito.
4. O contexto não incorpora patches ou outro texto dependente do estado vivo do
   Git. O delta content-addressed do snapshot é a evidência determinística de
   alterações. Uma transição Git sem mutação de fonte não altera frescor.

### Consequências e limites

O ledger append-only, snapshot, exclusão de artefatos gerados, SHA-256 e
publicação atômica permanecem inalterados. Um contexto de formato anterior pode
ficar stale até o próximo checkpoint explícito. Consumidores que executavam o
comando sem flags no início devem migrar para leitura e, opcionalmente,
`--check`. Uma mudança restrita aos quatro artefatos gerados exige validação de
ciclo de vida, não repetição automática da regressão funcional já evidenciada.

## ADR-040 — Recuperação limitada de saída estruturada local

**Data:** 2026-11-17

**Status:** Aceito para continuação autorizada do ciclo local

### Contexto

A tentativa `attempt-af7d0812-4b3c-439b-9e41-bbc14d9abfc5` alcançou
`GATES_PASSED`. O primeiro receipt M8 foi reconciliado com
`finish_reason=schema_invalid`, `output_tokens=4096` (teto do target),
`input_tokens=1737` e duração de 590 segundos. Não ocorreu erro de contexto.
O ledger também revelou que a reserva de inferência contabilizava a estimativa
segura de entrada, mas não somava o teto de saída, causando `over_estimate`.
O plano original limita a 12 chamadas; uma correção desta saída consome uma
chamada adicional à cerimônia canônica de seis vereditos e uma meta-revisão.

### Decisão

1. Reservar `estimate_tokens + max_output_tokens` no ledger para que a estimativa
   cubra entrada e saída; a admissão de contexto continua considerando entrada,
   teto de saída e margem separadamente.
2. Uma chamada reconciliada acima da estimativa não congela automaticamente o
   restante do orçamento. O ledger já registra o uso real; toda reserva nova
   precisa caber nos limites restantes de tokens, chamadas, escopos, tempo,
   custo e prazo. Excesso monetário e reserva incerta continuam bloqueando.
3. Para erro `schema_invalid` que consumiu exatamente o teto de saída, permitir
   recuperação na mesma tentativa somente com autorização humana corrente,
   saída reconciliada, nenhuma reserva aberta/incerta e uma versão compacta do
   prompt vinculada a um sidecar que referencia o plano e receipt originais.
   O payload enviado ao modelo limita evidências a um localizador curto e
   explicações do meta-revisor a 256 caracteres, como subconjunto dos schemas
   canônicos, sem alterar seus contratos de validação. Se o modelo local
   anunciar suporte a thinking, a recuperação envia `reasoning_effort=none` e
   `think=false`; a versão do prompt e o manifesto de recuperação registram a
   mudança de modo. Se a rota compatível ignorar o controle, a recuperação pode
   usar `/api/chat` nativo do mesmo serviço loopback, host, porta e modelo; a API
   efetiva precisa constar no sidecar de recuperação.
4. A extensão de chamadas é um evento append-only `LIMITS_EXTENDED`, de uma
   chamada por evento, até sete chamadas além do teto inicial do ciclo M8. Ela
   não eleva os tetos de tokens, custo, concorrência ou rotas. Com autorização
   humana explícita para continuar a tentativa bloqueada, no máximo dois desses
   eventos podem acrescentar exatamente 3.600 segundos cada ao limite de tempo e ao
   deadline, inclusive depois do deadline anterior; exige todas as reservas
   reconciliadas/liberadas e mantém o restante dos limites. O evento vincula os
   hashes anterior e novo, os valores e o prazo anterior/novo. O plano e os
   receipts originais não são editados.
5. `UNCERTAIN`, rejeição sem receipt, falha de integridade e evidência
   insuficiente não são recuperáveis por esta decisão. Overflow determinístico
   pré-reserva continua sendo resolvido somente por variante local previamente
   declarada no plano, conforme a política de contexto.
6. A auditoria final reconhece receipts M8 `schema_invalid` sem artefato de
   saída somente quando estão reconciliados e têm `output_sha256` e
   `output_locator` nulos. Eles entram na contabilidade e na cobertura de
   chamadas, mas nunca são associados a um veredito publicado.
7. Resultado observado da recuperação nativa: a chamada v6 foi admitida em
   `/api/chat`, mas expirou no cliente após 600 segundos sem receipt. O ledger
   preservou a reserva como `UNCERTAIN`; a tentativa permanece em
   `GATES_PASSED`, sem veredito M8, disposição ou auditoria final. Esta condição
   não autoriza nova chamada nem retomada da mesma tentativa. Só evidência
   verificável de não consumo pode remover a ambiguidade conforme os contratos
   do ledger; caso contrário, uma execução futura requer nova identidade e raiz,
   depois de resolver a causa do timeout.
8. Em planos de tentativas novas, targets de júri recebem timeout de 900
   segundos; produtores permanecem em 600. Os cinco receipts M8 anteriores
   consumiram entre 553 e 590 segundos cada, sempre com `output_tokens=4096`,
   mostrando que o teto de 600 segundos não oferecia folga operacional para o
   júri. Esta mudança só afeta planos novos; não altera a configuração da
   tentativa existente nem a reserva `UNCERTAIN`.

### Consequências e limites

O modo de recuperação precisa verificar e registrar o binding da falha antes
de criar qualquer nova reserva. A nova chamada usa a rota/modelo originais e
um identificador de request distinto; receipts válidos já produzidos podem ser
reutilizados pelo runtime. O plano e o receipt originais permanecem imutáveis.
O limite do ciclo local segue em 120.000 tokens e custo externo zero,
concorrência um e host loopback. O tempo e o deadline podem receber no
máximo duas extensões locais hash-bound de 3.600 segundos sob autorização humana
explícita. Uma saída compacta ainda pode falhar no schema; nesse caso só uma
correção determinística com nova extensão explícita é permitida, dentro desses
limites. Na primeira tentativa registrada, cinco respostas compactas terminaram
em `schema_invalid`; a chamada nativa seguinte expirou após 600 segundos e ficou
`UNCERTAIN` sem receipt. O fail-closed impede continuar essa tentativa ou
despachar a mesma inferência novamente sem prova de não consumo. Os cinco
receipts M8 reconciliados duraram de 553 a 590 segundos no teto de saída;
targets de júri em planos novos usam 900 segundos para permitir folga, mantendo
600 segundos nos targets produtores. O plano congelado não é alterado.

## ADR-047 — Camada de conhecimento matemático adaptativo

**Data:** 2026-12-07

**Status:** Aceito para implementação local e validação offline

O modelo teórico e o contrato da biblioteca adaptativa vinculam a admissão
matemática a um ambiente lógico, a uma revisão de escopo e a evidências de
origem. O destino do manuscrito segue a política e o finalizador existentes.

1. O verificador recebe pares tipo/prova em Lean, sem comandos de arquivo
   vindos de propostas. A sintaxe aceita tem fronteira explícita e a execução
   local usa isolamento de rede e sistema de arquivos, tempo e memória
   limitados. O kernel verifica a declaração proposicional fechada. O recibo
   registra o tipo elaborado, axiomas alcançáveis e dependências diretas. A
   revisão científica é uma condição adicional, ligada à mesma entrada.
2. A identidade usa SHA-256 canônico com codificação versionada. O núcleo do
   lema é independente da proveniência. Uma raiz imutável vincula pai,
   ambiente, alterações e recibos. Um escritor serializado publica a raiz
   ativa depois dos objetos e da sincronização durável. Cada tentativa tem
   identidade própria e a recuperação consulta o histórico publicado.
3. O ramo local usa os recibos M6 congelados e a autorização e STOP vigentes.
   A biblioteca fica fora da autoridade de merge, dos treze gates do
   manuscrito, da rubrica e da decisão M10. M5 consome impacto validado como
   entrada da política existente e M6 conserva o filtro de admissibilidade.
4. Baseline, AMKL parcial e AMKL completa são modos explícitos de planejamento.
   As condições conservam o verificador e a política de axiomas. O controle
   de contexto de igual volume é uma política de seleção experimental separada
   dos três modos. A comparação usa recibos e começa somente em nova etapa
   autorizada pelo usuário.

### Fronteira operacional observada

O M12 contabiliza cada reserva do ledger como chamada. O M13 exige que o
conjunto de reservas corresponda exatamente aos recibos do runtime de
inferência. O ramo Lean local fica sem despacho no ciclo principal até que
exista um contrato de trabalho local compartilhado pelo orçamento e pelo
auditor. As evidências offline exercitam o kernel, os recibos congelados M6,
a disposição M10 e o planejamento M5 em raízes descartáveis.

A decisão de integração posterior é o ADR-048.

## ADR-048 — Contabilização e auditoria de operações formais AMKL

**Data:** 2026-12-08

Reservas Lean entram no ledger M12 com identidade do trabalho formal.
Eventos anteriores sem essa identidade continuam sendo reservas de inferência.
O limite de chamadas permanece em unidades de inferência. Ambas as operações
consomem tempo no mesmo saldo e obedecem ao prazo, STOP, pausa e incerteza.
O trabalho formal é serializado com as reservas abertas da execução e exige
configuração e autorização vinculadas à execução. O custo monetário e os
tokens da verificação local são zero.

A admissão precede o subprocesso. O resultado imutável identifica o ambiente
Lean, a entrada, a reserva e a duração observada. A recuperação pode reconciliar
um recibo já publicado. Admissão interrompida sem recibo conserva a reserva e
bloqueia novo despacho. A auditoria exige cobertura bijetiva por tipo e
preserva a verificação de rotas, resultados e recibos de inferência.

A condição experimental e as vistas passam pelos contratos canônicos de
planejamento e orquestração. M6 continua a única fronteira de despacho dos
papéis. O ciclo do manuscrito preserva seus gates e disposição. Testes de
integração usam Lean local e dublês explícitos de inferência.

O primeiro champion M3 usa `_directory_hash`. Champions promovidos pelo M10
usam `tree_hash`, como o challenger que os originou. O merge e os gates M7 e o M8 escolhem o
algoritmo pela identidade do champion e rejeitam bytes incompatíveis antes de
construir ou avaliar um challenger. A identidade `v0000` permanece vinculada
à origem M3 e o hash de versões promovidas não é reinterpretado como M3.
Durante a cópia para staging, M7 concede escrita ao proprietário nos arquivos
copiados para aplicar as operações. A origem permanece somente leitura e a
árvore publicada volta a ser congelada antes do rename.
As transições M7 em ciclos posteriores incluem o ciclo na chave idempotente,
pois dois challengers distintos podem ter o mesmo conteúdo. A primeira chave
histórica é preservada e toda repetição revalida identidade, payload e ciclo.

Nos ciclos posteriores sem AMKL, M6 fixa a identidade e o hash do champion
publicado no evento de planejamento antes do despacho. A repetição usa os
compromissos já registrados, inclusive quando a escrita do espelho M6 foi
interrompida. Eventos antigos continuam legíveis com a base original. O
júri M8 recebe a base que consta do challenger, mesmo após nova promoção.

Planos AMKL versão 2 acrescentam o tipo Lean dos alvos configurados. Todas as
condições elaboram esses alvos pelo ledger M12 em cada ciclo, inclusive o
baseline. O M13 verifica o recibo do ciclo correspondente. O sucesso observado exige uma certificação
com o tipo do alvo e a afirmação e o papel registrados no plano. A inspeção de
tipo não equivale a certificar o alvo. Planos legados continuam auditáveis e
não produzem essa medição por alvo sem o novo vínculo.

Para a fase de transferência, uma política AMKL pode vincular uma origem
irmã, o ID da execução, o ciclo final, o hash do último evento e a raiz
certificada. A fase usa um ciclo numa tentativa independente. Antes do
planejamento, M13 revalida a origem e a nova biblioteca instala somente os
objetos por hash necessários para reconstruir a vista. Os recibos M6 e o
histórico científico da origem permanecem na raiz original. M13 repete a
auditoria da origem ao verificar o destino. A raiz inicial só fica visível
depois de validar sua integridade no destino. Ausência ou alteração da
origem invalida a transferência. A origem deve ser uma tentativa de
construção sem uma transferência própria, o que limita a cadeia de auditoria.
Baseline continua sem carregar uma vista da biblioteca.

O comando local registra a medição experimental em nanossegundos do relógio
monotônico. Cada intervalo é atribuído uma vez às cinco fases dos contratos.
A preparação local após o preflight entra no planejamento do primeiro
ciclo. A recuperação inclui releitura e seleção da vista de biblioteca,
incluindo a instalação de uma vista transferida. Inspeção e prova Lean entram
em verificação. A revisão inclui S20 e M8–M10. A checagem M7 e a auditoria M13
também entram em verificação. A medição termina antes de publicar o resultado
final da tentativa e conserva fases parciais em falhas registradas. O
documento de medição pertence ao resultado imutável da tentativa e vincula
política, execução, ciclo e evento canônico quando este existe. Não é uma
segunda cobrança: o M12 preserva o saldo, os recibos e o prazo anteriores.
Ausência de medição em uma interrupção abrupta não implica custo zero.

Novos planos AMKL versão 3 entregam aos trabalhadores uma vista histórica
imóvel com seus próprios recibos de ciclos anteriores, com até oito entradas.
O hash dos bytes entra no locator e é conferido antes do despacho. A vista
não depende da ordem de admissão de outros trabalhadores no ciclo atual.
O snapshot global continua sendo evidência operacional do M6. Planos AMKL
versões 1 e 2 e o fluxo legado preservam suas vistas anteriores. O limite de
contexto e o gate independente de correção do manuscrito permanecem vigentes.

A coleta pode auditar um checkpoint de gate M7 com `CANDIDATE_BUILT` e
resultado terminal `gates_failed` vinculado ao relatório e ao evento. Ela
revalida a fonte, a síntese, a publicação formal e os mesmos vínculos de
recibos e orçamento do M13. O checkpoint exige ausência de chamadas de
julgamento naquele ciclo. A leitura conserva a evidência formal e os custos
de tentativas que não chegaram ao júri. Seu escopo não é uma disposição
científica e não autoriza avanço, retomada ou transferência da vista.

Medidas versão 2 registram o subtotal até o commit de `SYNTHESIS_READY`,
que fixa a publicação formal antes de construir o challenger. Cada parcela
do subtotal tem a mesma unidade e classificação do total por fase. A auditoria
vincula o subtotal ao evento e ao hash da publicação, e rejeita parcelas
superiores ao total. Um subtotal ausente em tentativa interrompida não é
imputado. A medição não implica que um alvo foi certificado. O certificado
por alvo continua sendo revalidado pelo auditor correspondente.

## ADR-049 — Atestação independente da correção matemática no M7

**Data:** 2026-12-08

**Status:** Aceito para implementação local e validação offline

O gate `correctness_math` exige aprovações vinculadas ao challenger, à
afirmação e ao recibo W22. A evidência 1.0.0 continha apenas um método e um
resumo. Um método `formal` não exigia certificado e nada impedia que a
identidade de um modelo constasse como verificador.

1. A evidência 1.1.0 (`math-evidence-attested.schema.json`) acrescenta a
   política da tentativa, o hash do texto e o tipo da afirmação e uma
   atestação de um destes tipos: `lean_kernel`, `human_review`,
   `symbolic_engine` ou `recalculation_program`. Não há um tipo para
   julgamento de modelo.
2. `config/math-evidence-policy.json` pertence à tentativa e é congelado antes
   da execução. O modo `attested` recusa evidência 1.0.0. A política registra
   a formalização Lean de cada afirmação, revisada por uma pessoa
   identificada, os revisores humanos autorizados e os programas de
   verificação com hash dos bytes.
3. Uma atestação `lean_kernel` é aceita quando o recibo de inspeção vincula o
   enunciado registrado a um tipo elaborado e o recibo de prova certifica uma
   declaração do mesmo tipo, no ambiente e na política AMKL autorizados. Um
   lema intermediário não aprova a afirmação. A declaração final do recibo
   deve ser o certificado do alvo publicado e auditado no mesmo ciclo.
4. Uma revisão humana nomeia um revisor registrado e o hash de conteúdo do
   challenger revisado. Um programa exige recibo Ed25519 assinado pelo
   executor independente cuja chave pública foi congelada na política.
   Entrada e saída canônicas, código de saída zero e conclusão positiva
   integram o recibo, com vínculo ao programa, política, challenger,
   afirmação e W22. O gate verifica offline, inclusive ao reler um relatório
   aprovado, e não executa o programa. A
   custódia da chave e a fidelidade do executor ao cálculo são premissas.
   Evidência legada de programa não pode aprovar.
5. Em todos os modos, papéis do LOOP, modelos, alvos e provedores presentes
   nos recibos de inferência da execução não podem aprovar. O modo legado
   continua aceitando a evidência 1.0.0 dos testes existentes, exceto o método
   `formal`, que passa a exigir atestação.
6. `attest_formal_claims` reutiliza a auditoria de publicação do M13 para
   localizar os certificados por alvo. Quando não há certificado do alvo
   registrado, nenhuma evidência é escrita e o gate permanece fechado. A
   biblioteca conserva os lemas admitidos sob a rejeição global.
7. O modo exclusivamente Lean usa listas vazias de programas e de
   revisores autorizados para aprovar. A formalização fixa bytes da fonte
   e âncora literal revisados por uma pessoa identificada. Para usar a
   mesma formalização nas duas versões, ambas precisam de vínculo
   pré-registrado e a âncora precisa coincidir.

A fidelidade entre a afirmação informal e o enunciado Lean continua sendo uma
responsabilidade humana registrada na política. O gate verifica os vínculos
dessa decisão, não a sua adequação semântica.

**Releitura após restauro em outro caminho (2026-12-08):** a revalidação
matemática de um `GateReport` aprovado reconstrói a síntese a partir dos
recibos M6. Esses recibos gravam o `immutable_path` absoluto dentro dos bytes
congelados vinculados por hash, logo uma árvore restaurada em outro diretório
continua nomeando a raiz que os gravou. Apenas essa releitura aceita tal raiz
de gravação. Todos os recibos da síntese precisam anunciar exatamente o caminho
canônico do próprio hash sob uma única raiz absoluta, sem `..`. Os bytes
continuam lidos somente do repositório canônico da raiz atual, com contenção,
`lstat` e SHA-256 exato. Síntese, publicação, gates, atestação e entrega M13
mantêm a exigência de que a raiz de gravação seja a raiz atual. A identidade da
raiz original não é verificável após o restauro; a integridade da releitura
repousa na cadeia de hashes do relatório até os recibos.

## ADR-050 — Revalidação de afirmações após a promoção

**Data:** 2026-12-08

**Status:** Aceito para implementação local e validação offline

O identificador de uma afirmação depende do hash da fonte em que foi
extraída. Depois de uma promoção no M10, as afirmações do quadro continuam
vinculadas ao champion anterior, e o planejamento AMKL do ciclo seguinte
recusa alvos fora da base planejada. Faltava uma regra explícita para decidir
quais afirmações podem ser reutilizadas pelo novo champion.

1. `revalidate_claims(root, run, cycle)` só atua depois de um snapshot
   `CYCLE_COMPLETE` do ciclo anterior. Sem promoção, devolve `current` e não
   escreve registro.
2. A promoção é lida do recibo de finalização do M10 (`PROMOTE`, destino,
   hash de conteúdo), do manifesto do challenger, do evento único
   `GATES_PASSED`, do relatório de gates verificado e das aprovações do gate
   `correctness_math`. Na primeira execução, o ponteiro do champion também
   precisa coincidir com o recibo.
3. Cada afirmação do champion anterior exige uma âncora literal na fonte
   efetiva. A continuidade direta exige a mesma âncora e a mesma árvore de
   conteúdo. Para uma árvore alterada, uma aprovação M7 com os dois
   vínculos formais revisados ou com revisão humana explícita de
   correspondência pode revalidar a afirmação. Obsolescência, ausência de
   âncora, remoção, ambiguidade e dependências bloqueadas ou desconhecidas
   impedem o reuso. Afirmações reutilizáveis ganham um identificador
   vinculado ao novo hash, com `supersedes`, `last_validated_cycle` e
   dependências remapeadas.
4. O registro `state/claims/<run>/revalidation-c####.json` é canônico,
   somente leitura e contém o recibo, a decisão e o hash do relatório de
   gates. A repetição recalcula o plano a partir do histórico do M10 e exige
   os mesmos bytes, mesmo depois de promoções posteriores. Um registro ou um
   ponteiro alterado é rejeitado.
5. `require_claims` recusa a reutilização de afirmações bloqueadas. O
   planejamento e a auditoria AMKL conferem a linhagem após a promoção.
   Regravar uma afirmação com o hash do champion promovido não produz essa
   linhagem.
6. A biblioteca AMKL não é alterada: lemas certificados permanecem
   reutilizáveis porque dependem do ambiente lógico e não do texto do
   manuscrito. A evidência M7 do ciclo anterior não é reaproveitada, pois
   está vinculada ao challenger anterior.

A revalidação herda a limitação do ADR-049: a correspondência semântica entre
o texto alterado e a afirmação depende de revisão. A comparação de bytes é
conservadora e não tenta decidir equivalência de TeX ou de linguagem natural.

## ADR-053 — Fragmento Lean 4.28.0 da fase 1

O verificador aceita as formas AST específicas de reescrita inversa,
existenciais com binders explícitos, módulo e divisibilidade. Na elaboração de
uma prova, só teoremas auxiliares efetivamente referenciados são reapresentados,
em ordem de dependência, ao kernel no ambiente original. A política de axiomas
e a coleta de dependências incluem os auxiliares. O hash do harness altera a
identidade do ambiente e requer recertificação do corpus sem migrar recibos
históricos.

## ADR-051 — Catálogo fechado de provedores de inferência

**Data:** 2026-12-08

**Status:** Aceito para implementação local e validação offline

O runtime M12.5 já tinha clientes HTTP compatíveis com a API da OpenAI para
loopback e HTTPS, com reserva, admissão, recibo e reconciliação. Para usar a
OpenRouter, a Provider API da Command Code ou o Ollama local faltavam o
caminho com prefixo `/api/v1/chat/completions`, identificadores de modelo com
namespace, a recusa de credencial ausente antes da reserva e a classificação
das falhas do provedor.

1. `article_loop/inference_providers.py` define um catálogo fechado
   (`ollama`, `openrouter`, `command_code`). Cada entrada fixa o endpoint, o
   tipo de backend e o nome da variável de ambiente da credencial. Quem chama
   escolhe o provedor pelo nome e informa apenas o modelo e os limites. Um alvo
   que não veio do catálogo é recusado. Provedores remotos exigem modo de
   privacidade remoto explícito, e um alvo pago exige preço.
2. O suporte a JSON Schema estrito da Command Code não foi observado: o alvo
   com `structured_output` exige reconhecimento explícito. A disponibilidade
   real de todos os provedores permanece "não verificada".
3. O caminho do endpoint estruturado continua exato em loopback
   (`/v1/chat/completions`). Em HTTPS, aceita até três segmentos de prefixo
   antes desse sufixo, sem consulta, fragmento ou `..`.
4. Modelos podem ter um namespace (`fornecedor/modelo`) no registro e no
   ledger. O identificador não forma caminhos.
5. Uma credencial ausente é recusada antes da reserva, com `sent=False`, sem
   reserva incerta. Erros HTTP 429, 401/403, 408 e 5xx e corpos de erro com
   status 200 recebem um `detail` diagnóstico. A contabilidade continua
   conservadora: depois da admissão, qualquer falha deixa a chamada incerta e
   não há nova tentativa automática.
6. O modelo informado pelo servidor e o custo informado pelo provedor
   (`usage.cost`) são registrados no log estruturado, que só aceita chaves da
   lista permitida. O custo canônico continua vindo da tabela de preços do
   alvo. O recibo não muda de esquema.
7. `.env.example` lista apenas os nomes `OPENROUTER_API_KEY` e
   `COMMAND_CODE_API_KEY`. Nenhum teste usa credencial real ou rede: as
   respostas HTTP são simuladas.

O comando `scripts/local_loopback_full_cycle.py` continua restrito ao Ollama
em loopback. A seleção de provedores remotos para as runs experimentais é
feita pela configuração das condições, depois de autorização explícita.

## ADR-052 — Condições experimentais isoladas e métricas pareadas da AMKL

**Data:** 2026-12-08

**Status:** Aceito para implementação local e validação offline

O experimento compara três condições sobre o corpus `amkl-corpus-v1`: A
(Baseline: biblioteca, recuperação e adaptação desligadas, certificação
ligada), B (Parcial: biblioteca e recuperação ligadas) e C (Completa). A
condição D fica reservada. A tag `amkl-experimental-base` é referência
histórica e não substitui A, que roda o código atual com a biblioteca
desligada.

1. `experiments/amkl-protocol-v1/protocol.json` fixa o corpus (pelo hash do
   manifesto), a ordem dos problemas, as variáveis controladas, as sementes de
   amostragem e de ordem do júri (listas distintas) e os orçamentos reduzido,
   intermediário e estendido.
2. `scripts/amkl_experiment.py plan` gera, para cada célula (condição,
   problema, semente), as configurações AMKL, a política matemática atestada,
   o manuscrito e o plano. A identidade da tentativa é
   `attempt-<uuid5 do rótulo da célula>`. Nada é executado.
3. Cada problema vira uma tentativa com uma afirmação de origem e um alvo
   `$source` com o enunciado Lean do corpus. O revisor de fidelidade da
   formalização precisa ser uma pessoa identificada (`human:`); o plano recusa
   papéis e modelos.
4. Isolamento: diretório, estado, ledger e biblioteca próprios por tentativa.
   B e C formam cadeias que só podem importar, por semente de transferência
   verificada pelo M13, uma tentativa anterior da mesma condição e semente. A
   nunca importa biblioteca. `isolation` recalcula as identidades a partir do
   protocolo e recusa diferenças nas variáveis controladas, no manuscrito, na
   política ou na semente do júri entre condições de uma mesma célula.
5. O comando local ganhou `--math-policy`, que congela a política atestada na
   tentativa e liga a atestação Lean do ADR-049 antes dos gates, e
   `--source-dir`, que lê o manuscrito de um diretório explícito sem tocar em
   `input/inbox`.
6. `row_from_audit` projeta cada tentativa uma vez a partir da auditoria M13
   (custos por ciclo e certificados por alvo). Tentativas interrompidas usam o
   ledger e entram no denominador, assim como as rejeitadas e as bloqueadas
   por gate. `summarize` informa taxa de certificação, uso por objetivo
   certificado, reutilização de lemas, amortização acumulada e os contrastes
   pareados B−A, C−B e C−A, sempre em unidades originais.

Na Fase 4, a interface experimental material exige registro com SHA-256
guardado pelo operador antes da execução. O censo inclui toda tentativa
prevista, mesmo sem artefatos. As células usam os mesmos bytes de entrada por
problema, configurações efetivas, papéis, cotas e identidade Lean. A versão
material tem escopo de catálogo Ollama local com digest fixado por papel.
O registro material reabre o manifesto por alvo e calcula SHA-256 da
configuração e de todas as camadas no armazenamento declarado do daemon.
O catálogo consultado antes e após a resposta precisa observar o mesmo
manifesto. B/C importam somente a publicação final do predecessor imediato
do mesmo fluxo.
O runner vincula o registro e os arquivos imutáveis ao plano aprovado e recusa
estado inicial reutilizado. Os relatórios reabrem M12/M13 e separam confirmação,
observação parcial e consumo desconhecido. A unidade de análise é o fluxo
pareado por rótulo de réplica. Dependência do termo e aquisição anterior não
identificam contribuição causal. As soluções novas ficam fora do checkout;
produtores recebem apenas material público pela fronteira sem ferramentas de
arquivo ou por montagem com lista de permissão. O corpus v1 segue público.

Limitações registradas no protocolo: os clientes compatíveis com OpenAI não
enviam `seed`, a ordem do júri é fixa no código atual e as sementes
identificam réplicas pareadas, sem garantir reprodutibilidade bit a bit.


## ADR-054 — Agência cumulativa, transferência e estágio formal

**Data:** 2026-12-08

O protocolo da fase 2 preserva o corpus e o protocolo histórico. As
três condições têm o mesmo teto de dois ciclos. B e C podem instalar a
vista final auditada de uma célula anterior do mesmo protocolo, condição
e semente. O destino fixa a identidade da célula, e o M13 verifica cada
elo e os compromissos de evento e raiz. A rejeição científica conserva
o que foi certificado. A vista pode estar vazia. Políticas legadas sem
identidade experimental conservam a transferência de um ciclo e um elo.
As releituras da cadeia podem reutilizar em memória o SHA-256 de um
arquivo Lean se dispositivo, inode, tamanho, mtime e ctime coincidirem
com a leitura validada. A identidade formal continua calculada sobre
os mesmos hashes, e arquivos modificados são reabertos. Durante uma
única auditoria somente leitura, verificações repetidas reutilizam
o inventário fixado na entrada. A auditoria reconfere o inventário
e os bytes do harness antes de devolver o parecer. Uma nova auditoria
reabre a origem e repete a validação.

Em C, uma redução pública usa apenas enunciados e uma implicação
verificável pelo Lean. Premissas instanciadas exigem recibos formais
do ciclo. Uma atribuição por produtor e por família pode acrescentar
uma rota ou mudar a tarefa M6 de um papel já ativo. A cobertura
periódica considera até uma atribuição adicional, no mesmo limite de
planejamento. As verificações usam o ledger M12. Os planos e as vistas
M6 congelam a obrigação e a prova composta proposta. Admissão continua
a exigir revisão e Lean. B recupera lemas, sem atribuição adaptativa.

A memória de investigação registra hipóteses de trabalho, estratégia e
disposição dos extratos e das buscas. Persiste separada da biblioteca
certificada, com origem ligada ao ciclo, aos recibos ou à redução.
Uma refutação só tem força formal se a negação tiver certificado próprio.

Antes de publicar uma nova raiz, a admissão salva por submissão o
resultado sob o digest da entrada, do pai e da autoridade. A retomada
reconstrói o lote a partir desse estágio, com os mesmos pré-requisitos.
A execução M12 precisa reconciliar os recibos antes da publicação e o
M13 continua a verificá-los. Sem evidência durável de despacho não se
infere consumo zero. A troca do ponteiro permanece a fronteira de
visibilidade. Pendências distinguem ausência, rejeição, indisponibilidade,
ciclo e dependência de outro bloqueio.

## ADR-055 — Inferência por papel no runner AMKL

**Data:** 2026-12-08

Uma tentativa AMKL configurável congela catálogo fechado, um alvo por papel,
permissão explícita de envio por papel, moeda e teto monetário. M5 a M13 e Lean
continuam no host. O M6 transmite apenas a tarefa e vista autorizadas. O M8
transmite a publicação cega ou os resumos neutros canônicos do júri. Os modelos
e grupos declarados de produtores e avaliadores são disjuntos. A rota
OpenRouter fixa um upstream, exige parâmetros estruturados e desativa fallback.
O preflight local consulta a identidade por digest e recusa encaminhamento
Ollama reconhecido para a nuvem. O serviço e os pesos pertencem à base de
confiança do operador.

Recibos novos carregam identidade solicitada e observada, tokens, custo
informado, cotação, reserva e débito. O ledger vincula o hash do recibo.
Preço informado em moeda conhecida é confirmado no sentido de declaração do
provedor. Na ausência dele, o ledger mantém o teto da chamada como débito e a
cotação permanece estimativa separada. Custo desconhecido jamais libera saldo.
Recibos históricos mantêm seus esquemas. Identidade divergente, custo acima da
reserva, envelope ambíguo e incerteza bloqueiam continuidade científica.

A entrada configurável usa autorização humana para o hash do plano e uma
admissão durável de uso único. Nenhuma via repete uma operação admitida.
A reconciliação contábil pós-interrupção usa apenas recibos ou saídas duráveis
vinculados à admissão original, sem rede, sem estender tetos e sem reabrir o
ciclo. As verificações da fase são offline e não atestam disponibilidade,
cobrança real, pesos remotos ou qualidade científica de modelos.

## ADRs 056–061 — origem comum (propostos em 2026-12-08)

Os seis registros abaixo estão **PROPOSTOS**. Nada foi implementado e nenhum
contrato vigente mudou. A base é o commit `3ee3636` (tag `amkl-pilot-v1`).

### Evidência experimental

Uma amostra por célula; mostra existência, não taxa. Os artefatos brutos ficam
em `arquivo-historico/local/diagnosticos-amkl/amkl-pilot-p02/`, fora do Git e só na máquina do operador. Os
SHA-256 dos índices permitem conferi-los:

| Índice | Conteúdo | SHA-256 |
| --- | --- | --- |
| `EVIDENCE-v2.sha256` | piloto P02 | `592023b0cabbad527abef70e20e6dafab430f3a6d2ec376a0b06eded83d9591d` |
| `diagnostic/SHA256SUMS` | diagnóstico local (E-L) | `c3f2443023a04a9bd72d804fd93fdd7db41e6e00d43e12b176e9fe071964ec84` |
| `remote/SHA256SUMS` | primeira rodada remota (E-R1) | `7c10e17100e5c9c409611a25a6d437dc9caa1bf8de6a482dc22fa0e9ce37cec1` |
| `remote2/SHA256SUMS` | rodada de contratos (E-R2) | `7095edf0387df2c7723650d3897eb6977c955472a61c3ae7b5d15ca24c79039a` |

- **Piloto P02:** W31 e W21 terminaram sem extract nem decisão; W22 atingiu o
  teto de 2.048 tokens e a saída rejeitada não foi gravada.
- **E-L:** W22 repetido entrou em laço dentro de `patch`; penalidade de
  frequência encerrou o laço, mas a saída violou `uniqueItems`. Remover contexto
  não fez W31 entregar o extract. O produtor de 3B não provou o alvo, nem com as
  regras do verificador. Spark e Qwen3.5 gastaram o teto em raciocínio.
- **E-R1** (`stealth/tinsel-alpha` via OpenRouter): matemática isolada com
  schema simples gerou prova certificada; as sete requisições com o schema de
  payload de `AgentProposal` receberam HTTP 400.
- **E-R2:** `oneOf` e `uniqueItems`, isolados, dão HTTP 400; `minLength`,
  `minItems` e `const` juntos e `anyOf` são aceitos; `minimum`, `maximum` e
  `pattern` não foram testados. Com schema simplificado, os quatro pedidos de
  papel foram aceitos; W31 e W22 validaram no schema oficial; o extract de W31
  usou `ring` e o Lean o rejeitou; W21 e a variante com campo próprio atingiram
  o teto sem conteúdo, com bloco de raciocínio cifrado e
  `completion_tokens: 0`.

### A infraestrutura remota da fase 3 e o diagnóstico

Não há contradição entre o que a fase 3 declarou e o que se observou:

- O ADR-055 integrou ao runner uma entrada configurável (`--inference-config`)
  com modalidades local, remota e híbrida, validada **offline com provedores
  simulados**. `docs/amkl-fase-03.md` deixa em aberto conta, modelo, preço,
  identidade e respeito ao esquema. A frase final do ADR-051, que restringe o
  runner ao loopback, vale hoje apenas para a entrada antiga.
- O diagnóstico remoto usou scripts avulsos fora do runner. Ele **não exercitou**
  essa infraestrutura. As notas locais que dizem que o runner "só aceita
  loopback" estão incorretas; permanecem como evidência e são corrigidas aqui.
- As limitações reais são estas. Observada em serviço: o schema de payload não é
  aceito por este provedor. Por leitura de código, sem execução: (a) a rota AMKL
  remota exige teto por chamada maior que zero, logo um modelo de preço zero não
  é configurável sem declarar preço fictício; (b) a rota OpenRouter exige
  upstream fixo e envia `data_collection: deny`, não testado com um preview
  anônimo; (c) um uso informado como zero seria aceito como disponível.

## ADR-056 — Projeção de schema compatível com cada provedor

**Data:** 2026-12-08 · **Status:** IMPLEMENTADO (validação offline)

**Motivação.** O mesmo schema serve para restringir a geração e para validar. Um
provedor que não implementa uma construção recusa a requisição inteira.

**Evidências.** E-R1 (7 de 7 recusas) e E-R2 (`oneOf` e `uniqueItems`).

**Decisão proposta.** Derivar um schema de transporte por dialeto declarado no
alvo, a partir do schema de payload. A projeção só remove restrições ou as troca
por forma aceita (`oneOf` para `anyOf`, `const` para `enum`). A resposta é
sempre validada localmente, **integralmente**, pelo schema oficial; nada nele é
flexibilizado. Dialeto, projeção e hash entram no plano e no recibo. Construção
sem regra de projeção falha antes da reserva.

**Contratos afetados.** `model_output_schema` e `agent_proposal_payload_schema`
(`inference.py`), `build_openai_structured_request` (`inference_backends.py`),
catálogo do ADR-051, plano e recibo.

**Dependências.** Nenhuma para a função de projeção; ADR-061 para a declaração
do dialeto no alvo.

**Aceitação.** Projeção determinística e hash-bound; toda saída inválida no
oficial continua rejeitada, inclusive duplicatas e variantes mistas de `anyOf`;
alvo sem dialeto declarado não despacha.

**Riscos de regressão.** Geração menos restrita e mais rejeições locais;
mudança dos bytes da requisição em rotas que hoje funcionam; leitura de recibos
históricos.

**Implementação.** Campo opcional `schema_dialect` no alvo, com valores
`json_schema_full` e `json_schema_subset_v1`; é obrigatório nos alvos remotos do
AMKL e proibido nos locais, cujos hashes de política não mudam. `project_schema`
(`inference.py`) remove `uniqueItems`, limites, `pattern`, `format` e
condicionais, troca `oneOf` por `anyOf` e `const` por `enum`; qualquer outra
construção falha antes da reserva. A validação local não mudou. O dialeto entra
no hash da política, e `transport_schema_sha256` no recibo; o M13 exige sua
presença conforme o alvo, sem recalcular o valor. Pendente: aceitação do schema
projetado pelo provedor real nesta versão exata.

## ADR-057 — Campo dedicado às demonstrações Lean

**Data:** 2026-12-08 · **Status:** IMPLEMENTADO (validação offline)

**Motivação.** A prova viaja como JSON serializado e prefixado dentro de
`evidence_locators`, campo destinado a localizadores.

**Evidências.** Sem extract no piloto e em E-L. Em E-R2 o formato atual
**funcionou** uma vez, e a variante com campo próprio ficou sem conteúdo. A
evidência a favor é fraca.

**Decisão proposta.** Campo tipado, só para W31–W33, com claim, locator, nome,
enunciado, prova e dependências. O harness deriva o extract canônico desses
campos. Rastreabilidade: papel, tarefa, recibo e hash do extract. A
certificação continua independente, feita pelo Lean local; a presença do campo
ou a confiança declarada nunca valem como prova.

**Contratos afetados.** Schema `AgentProposal` (nova versão),
`amkl/evidence.py`, vista do produtor em `amkl/operational.py`, M13.

**Dependências.** ADR-056, ADR-058; ADR-059 para o caso sem prova.

**Aceitação.** O mesmo conteúdo gera o mesmo `identity(extract)` pelos dois
formatos; recibos antigos seguem verificáveis; prova rejeitada não vira lema;
comparação avulsa autorizada mostra ganho antes da adoção.

**Riscos de regressão.** Dois caminhos de extract divergentes; quebra de replay
e de M13; mais tokens por resposta.

**Implementação.** Propriedade opcional `lean_proofs` no schema oficial, sem
troca de `schema_version`: recibos antigos seguem válidos. O payload de modelo a
exige (lista possivelmente vazia) somente para W31–W33 em raízes com
`config/amkl.json`; os demais contratos não mudam. `producer_extracts` lê o campo
e o formato inline e produz o mesmo `identity(extract)`; repetição idêntica nos
dois conta uma vez. A certificação continua sendo do Lean local. Limites de
comprimento acima de 1024 não são enviados a decodificadores por gramática.
Pendente: a comparação autorizada com modelo real, que a proposta pedia antes da
adoção; o usuário autorizou implementar antes dela.

## ADR-058 — Capacidades do verificador declaradas no prompt

**Data:** 2026-12-08 · **Status:** IMPLEMENTADO (validação offline)

**Motivação.** O produtor não sabe que não há Mathlib nem quais táticas o
`Verify.lean` aceita.

**Evidências.** E-R2: `fun a b => by ring` rejeitada. E-L: `mul_add` sem
namespace; com as regras, o 3B passou a usar `Nat.mul_add`, mas entrou em laço.

**Decisão proposta.** Incluir nas vistas dos papéis que escrevem ou revisam
provas: versão do Lean, ausência de Mathlib e de imports, formas de termo e
táticas aceitas, e axiomas permitidos. A descrição é mantida junto da gramática
e não contém lemas ou estratégias do problema.

**Contratos afetados.** Vista do produtor (`amkl/operational.py`), versão de
prompt, identidade do ambiente e do plano.

**Dependências.** Nenhuma. É a primeira a implementar.

**Aceitação.** Teste que falha se a lista divergir de `termKinds`/`tacticKinds`;
nenhum conteúdo de solução de referência; chamada avulsa autorizada com prova
certificada.

**Riscos de regressão.** Texto desatualizado; mais contexto; contaminação das
condições A/B/C se aplicado de forma desigual, o que exige nova versão do
protocolo.

**Implementação.** `verifier_rules` em `amkl/verification.py`, com a grafia de
cada `kind` de `Verify.lean`; as vistas de W31–W33 e de W21/W22 recebem a chave
`verifier_rules`, igual nos três modos. `Verify.lean` não mudou, logo a
identidade do ambiente é a mesma. Vistas antigas são lidas do disco e seguem
válidas. Pendente: efeito sobre um modelo real.

## ADR-059 — Pré-condições de despacho e operação NO_OP

**Data:** 2026-12-08 · **Status:** IMPLEMENTADO (validação offline)

**Motivação.** Revisores são chamados sem objeto, e o schema obriga uma
alteração mesmo quando não há nenhuma.

**Evidências.** W21 e W22 receberam `extracts: []`; no piloto e em E-L surgiram
patches inventados. Em E-R2, W22 apenas anotou a ausência.

**Decisão proposta.** Despachar revisão somente quando houver ao menos um
extract elegível (válido no formato e dentro do escopo). Sem objeto, registrar
um desfecho local durável, com motivo, sem inferência e sem aprovação. Adicionar
a operação explícita `NO_OP`, com justificativa, que não altera artefato e não
conta como revisão favorável.

**Contratos afetados.** Schema `AgentProposal`, `amkl/operational.py`,
orquestrador M6, pacote S20, merge canônico, M13, contagem de chamadas do plano.

**Dependências.** Nenhuma para o despacho; ADR-056 para projetar a variante nova.

**Aceitação.** Ciclo sem extract não chama W21/W22, não publica lema e continua
auditável; `bind_extract` segue exigindo as duas revisões quando há extract;
`NO_OP` não produz diff.

**Riscos de regressão.** Máquina de estados à espera de recibo ausente; um ciclo
vazio parecer sucesso; métricas pareadas com número de chamadas diferente.

**Implementação.** Variante `no_op` (com justificativa) no schema oficial; M7 e
gates a ignoram, e ela não é aprovação: aprovações continuam sendo decisões de
escopo explícitas. Em S20, W21 e W22 só são despachados se houver extract
elegível; sem objeto, o harness publica um recibo determinístico `noop-…`, sem
rota, reserva ou inferência, que o M13 recalcula a partir da vista congelada.
Extract fora do escopo ou malformado deixa de abortar o ciclo: fica em
`ineligible_extracts` na vista do revisor e não é revisado.

**Desvio da proposta.** O W22 é o único autor do pedido canônico
`correctness_math`, exigido pelo gate M9. Para um ciclo sem prova não ficar
sempre bloqueado, o `NO_OP` local do W22 mantém o pedido para os claims do
ciclo. O pedido não aprova nada; a verificação independente segue obrigatória.
O custo é que, nesses ciclos, o W22 não faz a sua leitura livre do artigo.

## ADR-060 — Limites de geração, evidência rejeitada e consumo desconhecido

**Data:** 2026-12-08 · **Status:** IMPLEMENTADO (validação offline)

**Motivação.** Cadeias sem limite permitem laços, a saída rejeitada se perde e o
consumo informado pode não refletir o real.

**Evidências.** Piloto (saída de W22 perdida); E-L (laços, duplicatas); E-R2
(teto atingido com `completion_tokens: 0`).

**Decisão proposta.**
1. `maxLength` e `maxItems` no schema oficial, calibrados pelos papéis.
2. Duplicatas rejeitadas na validação local; nunca removidas em silêncio.
3. Detector determinístico de repetição, com limiar declarado, que marca e
   bloqueia a saída.
4. Preservar a resposta rejeitada como dado não confiável: arquivo separado,
   limitado em tamanho, com hash, permissão restrita, sem cabeçalhos nem
   credenciais, nunca realimentado em prompt.
5. Uso ausente, contraditório (zero com conteúdo ou com `length`) ou parcial é
   desconhecido: debita o teto da chamada em tokens e dinheiro.

**Contratos afetados.** Schema oficial, `inference.py` (validação, recibo,
ledger), `budget.py`, armazenamento M12.

**Dependências.** ADR-056 (limites que o provedor não aceite ficam só locais).

**Aceitação.** `length` com uso zero debita o teto; saída rejeitada presente e
com hash no recibo; laço sintético detectado; texto legítimo repetitivo dentro
do limiar passa; nenhum retry novo.

**Riscos de regressão.** Falso positivo em LaTeX ou Lean; orçamento esgotar
antes por débito conservador; retenção de conteúdo sensível.

**Implementação.** (1) `maxLength` e `maxItems` no `AgentProposal`; valores
generosos, ainda não calibrados com saídas reais. Limites de comprimento acima de
1024 não entram no schema de geração, porque decodificadores por gramática podem
não compilá-los; valem na validação canônica, onde excedê-los é resposta
rejeitada. (2) `uniqueItems` em operações e provas, e chave JSON repetida é
rejeitada. (3) `degenerate_repetition`: unidade de até 200 caracteres, com letra
ou dígito, repetida 12 vezes seguidas em 600 caracteres ou mais; reconhece os
dois laços dos diagnósticos. (4) Resposta rejeitada em
`state/inference/<run>/rejected/<call_id>.txt`, modo 0600, até 256 KiB, nunca
relida; o log guarda hash e tamanho. Corpo que reflita credencial não é gravado.
(5) Uso ausente, parcial, `input = 0`, ou `output = 0` com conteúdo ou `length`
vira desconhecido: a reserva fica `UNCERTAIN` pelo teto, e custo informado abaixo
do teto não é aceito. Nenhum retry novo.

**Residual.** Laços que variam a cada repetição não são detectados; os schemas de
júri mantêm os limites que já tinham.

**Custódia opcional do piloto local P02.** O plano configurável pode habilitar
a captura do corpo HTTP limitado no adaptador Ollama de loopback. Cada evidência
é publicada uma vez, com permissões restritas, SHA-256, identidade da chamada e
estado de leitura. Corpos incompletos mantêm apenas os bytes observados.
Respostas com sinais de credenciais ficam sem corpo persistido. Registros
laterais vinculam o texto à saída canônica e ao recibo existente. O M13 e a
reconciliação conferem essa evidência nas tentativas que a exigem. A captura
não entra em prompts, não substitui recibo e não altera os critérios de
inferência, certificação ou admissão de lemas.

## ADR-061 — Rotas remotas explícitas sobre a infraestrutura existente

**Data:** 2026-12-08 · **Status:** IMPLEMENTADO (validação offline)

**Motivação.** A rota configurável existe, mas não cobre o que o primeiro ensaio
real precisaria declarar.

**Evidências.** E-R1 e E-R2; limitações (a) a (c) acima; os prompts locais
carregavam caminhos absolutos do operador, trocados por alias nos scripts
avulsos. Que a rota remota do runner os envie é inferência de código.

**Decisão proposta.** Estender o catálogo do ADR-051 e o escopo do ADR-055, sem
cliente novo: modelo e upstream exatos, sem fallback nem roteamento dinâmico;
dialeto de schema (ADR-056); preço declarado, admitindo zero com verificação e
limite próprio de chamadas e tokens; política de dados por alvo e
`remote_context_roles`; locators substituídos por aliases no texto enviado;
validade do modelo; ensaio de compatibilidade autorizado antes do plano.

**Contratos afetados.** `inference_providers.py`, `inference.py`
(`InferenceTarget`, privacidade), `execution.py` (materialização), plano,
preflight, ledger.

**Dependências.** ADR-056 e ADR-060.

**Aceitação.** Preço zero configurável sem valor fictício e bloqueado se mudar;
prompt remoto sem caminho local, com hashes preservados; modelo ou upstream
divergente bloqueia; credencial só no ambiente do processo.

**Riscos de regressão.** Enfraquecer o teto monetário ou a privacidade; quebrar
planos congelados; alias mudar a identidade do contexto.

**Implementação.** Rota remota gratuita é `paid: false` com preços zero
declarados em USD; não há preço fictício, o teto monetário é zero e qualquer
cobrança informada vira `PROVIDER_COST_OVERRUN` e bloqueia novas reservas. Os
limites de chamadas e tokens da execução continuam valendo. Alvos remotos do
AMKL declaram `data_policy` (`deny`/`allow` no OpenRouter, `provider_default` no
Command Code) e, opcionalmente, `valid_until`, recusado antes da reserva. Nos
prompts remotos, o caminho do projeto vira `project:`; hashes de contexto e de
itens são os dos bytes locais; um caminho local remanescente recusa o despacho.
Modelo e upstream exatos e ausência de fallback já existiam.

**Residual.** O ensaio de compatibilidade antes do plano é procedimento do
operador, não é imposto pelo código. Um provedor gratuito que informe custo sem
moeda continua bloqueado. Gratuidade e retenção de dados são declarações do
operador; o harness não as verifica no provedor.

## ADR-062 — Gateway OmniRoute em loopback como rota remota

**Data:** 2026-12-08 · **Status:** variante do gateway validada offline no escopo da rota; despacho bloqueado

**Motivação.** O operador quer usar modelos remotos por um gateway local. O
catálogo do ADR-051 só admite HTTP em loopback para provedor local e exige HTTPS
para remoto.

**Decisão.**
1. Provedor `omniroute` no catálogo, com endpoint único
   `http://127.0.0.1:20128/v1/chat/completions`, credencial
   `OMNIROUTE_API_KEY` e backend remoto existente. É a única exceção ao HTTPS.
2. A rota é remota: `local: false`, privacidade `scoped_remote`, aliases de
   caminho, `schema_dialect`, `data_policy: provider_default` e preços declarados.
3. O catálogo exige IDs explícitos `provedor/modelo` e recusa seleção
   automática ou nomes de combo sem provedor. A seleção desta execução
   fixa Hydrogen e Sonnet sob `agy/` (Antigravity).
4. A identidade servida vem de `X-OmniRoute-Model` e `X-OmniRoute-Provider`; o
   provedor esperado é declarado em `reported_upstream`. O nome sem o prefixo
   pedido é aceito, porque o provedor é conferido à parte.
5. A requisição pede sem cache, sem memória e sem compressão. Resposta com
   cache, fallback ou compressão é falha da chamada, sem nova tentativa.
6. Isolamento: `scripts/amkl_gateway_isolation.py` executa o runner num namespace
   de rede cujo único destino IP é o gateway. O preflight e o backend verificam
   o namespace Linux, suas interfaces, rotas, capacidades e o listener local
   antes de aceitar a rota. Uma seleção AMKL que usa OmniRoute exige que todos
   os destinos sejam OmniRoute, pois a ponte expõe somente esse gateway.
7. A admissão live exige evidência da política efetiva que veta substituição
   de modelo antes do envio upstream. O backend recusa o despacho antes da
   reserva enquanto não houver uma verificação suportada. Um rótulo local,
   a lista de modelos do catálogo e sinais de fallback em cabeçalhos de
   resposta não satisfazem a condição.

**Variante em avaliação.** O patch para uma instância dedicada fixa a
seleção por requisição, recusa mudança de executor e verifica o modelo
Antigravity no JSON imediatamente antes do transporte. Os testes da rota
com upstream simulado e das recusas HTTP no standalone 3.8.55 passaram
offline, conforme `docs/amkl-adr-062.md`. A admissão do runner continua
fechada até que a instância que o atenderá seja identificada e validada.

**Sem mudança.** Disjunção de modelos e grupos entre os quinze papéis `Wxy` e os
avaliadores (ADR-055), schemas de recibo, gates, M13 e Lean.

**Limites.** No OmniRoute 3.8.55, o fallback de emergência é configurável no
serviço e a lista de modelos permitidos pode considerar o alias solicitado
junto ao destino resolvido. A restrição efetiva do deploy e todas as vias de
roteamento precisam ser verificadas. Identidade, upstream, cache e custo são
declarações do gateway. O custo do cabeçalho e o identificador da requisição
do gateway não entram no recibo. O isolamento é de rede IP e mantém o acesso
ao filesystem e a sockets Unix nomeados.

### ADR-062 — Fase 2.1

Na variante dedicada, um `Idempotency-Key` estável identifica uma chamada
OpenAI não streaming. A reserva é exclusiva e durável, anterior ao transporte,
e é mantida em caso de falha ambígua. A repetição da chave é terminal.
Valide o campo `response.modelVersion` do SSE Antigravity antes de qualquer
tradução. A identidade precisa corresponder ao ID exato pedido ou ao mesmo
ID nativo já verificado no envelope de transporte. Identidades divergentes,
ausentes ou malformadas produzem erro de identidade sem fallback. Um erro HTTP
do upstream preserva o status e usa uma mensagem sanitizada. Redirecionamento
HTTP e nova seleção após erro ficam bloqueados no modo dedicado.

O recibo versionado do gateway vincula a chave, o pedido, o destino no
transporte, a identidade original validável, o modelo confirmado, o provedor,
os status e os hashes dos corpos. A evidência é separada dos recibos AMKL
existentes. A normalização não pode fornecer a evidência que autoriza a si
mesma. A implantação, o vínculo do recibo com o runner e a validação real do
metadado declarado pelo provedor exigem autorização própria.

### ADR-062 — Fase 2.3

A instância dedicada assina um desafio recente no endpoint fixo da ponte.
A chave pública e o SHA-256 da política são fixados no catálogo da tentativa.
A política assinada tem um identificador de instância, modelos e destino
HTTPS exatos e descreve os controles impostos no caminho físico de envio.
A requisição carrega o hash da mesma política e uma chave de idempotência.
No despacho, o cliente repete o desafio na própria conexão TCP usada para
enviar o chat. Se a conexão fechar, o cliente recusa o envio sem reconectar.
A prova carrega um instante de emissão assinado e vale por dez segundos.
O proxy encaminha o desafio apenas na rota dedicada com assinatura habilitada.
O cliente e o dispatcher da geração são da mesma versão do Undici, com
verificação de certificado e hostname.
O recibo assinado vincula a política, a requisição HTTP, o destino, os modelos
observados e os hashes das respostas. M13 revalida a assinatura do recibo
persistido. Esta confiança depende da custódia da chave de assinatura e do
binário instalado pelo operador. A evidência do gateway permanece distinta
da autenticação independente da identidade declarada pelo provedor.

Alvos em assinatura mensal podem omitir tarifa por token. A admissão exige
um teto documentado de cobrança adicional por chamada e um teto total
declarado pelo operador. O teto reservado segue debitado quando a cobrança
é desconhecida, sem ser registrado como custo observado. Limites de
chamadas, tokens, tempo, concorrência e retries continuam aplicados pelo
ledger. Famílias observadas podem ser registradas com compartilhamento e
limites da assinatura desconhecidos. Configurações e recibos anteriores
continuam legíveis. A Fase 2.3 usa exclusivamente upstream sintético.

### ADR-062 — Seleção candidata dos modelos ChatGPT Luna

A configuração v2 admite uma segunda dupla declarativa pelo mesmo OmniRoute.
`chatgpt/gpt-6-luna` corresponde aos produtores e `chatgpt/gpt-5.6-luna-low`
aos jurados e ao meta-revisor. A validação fixa o provedor `chatgpt` e
vincula cada papel à família do seu modelo. O campo de grupos de quota
observados fica vazio enquanto a independência das quotas for desconhecida.
Os IDs e as famílias dos modelos são distintos. A franquia da conta
continua sem demonstração de separação.

O preflight da dupla Luna devolve bloqueio local, antes de sondar a rede.
O fluxo Sign in with ChatGPT não aceita um teto de saída por requisição.
Nenhuma prova assinada da variante Antigravity pode aprovar a dupla Luna.
A seleção pode ser preparada para inspeção com a configuração v2 atual.
O despacho depende de um transporte que aplique os limites e de evidências
de política, quota e custo correspondentes. O verificador de política e
recibos em uso continua restrito ao contrato Antigravity anterior.
[Limitações do plano ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/preview-limitations)

### ADR-062 — Fase 2.7

A política dedicada de versão 2 declara `output_token_limit` com o campo
`request.generationConfig.maxOutputTokens` aplicado no transporte
Antigravity. O cliente exige essa versão tanto na sondagem como no desafio
da conexão do chat. HTTP 204 continua sendo preflight CORS sem prova. A
política de versão 1 pode ser lida para auditoria e não autoriza novo envio.

O ingresso assinado valida um inteiro positivo em `max_tokens` ou
`max_completion_tokens`. Se ambos forem enviados, devem ser iguais. O
gateway normaliza a entrada para `max_tokens`, preserva o hash do corpo
original e confere o valor no corpo final antes da reserva de despacho.
Ausência, conflito, alteração na tradução ou formato incompatível encerram
a solicitação no gateway. A rota ChatGPT da assinatura permanece bloqueada
antes do envio porque descarta o parâmetro e não aplica o teto exigido.

O recibo assinado de versão 3 vincula o teto a `output_token_limit` e guarda
o SHA-256 em `upstream_request_sha256` do corpo efetivamente despachado.
O runner confere o teto contra a requisição e a auditoria confere contra o
teto persistido na evidência do provedor. Recibos assinados de versão 2
continuam legíveis. Um recibo antigo não pode aprovar uma nova chamada
na política de versão 2. As verificações desta fase são offline.

### ADR-063 — Orçamento de geração por chamada

Novos planos de inferência roteada podem ativar um contrato de geração
vinculado pelo SHA-256 do Markdown. A configuração pode reduzir o teto por
run, papel e alvo. O runner recompila o prompt com o teto efetivo antes
de reservar entrada e saída no M12. O preflight soma as reservas planejadas
por ciclo e por escopo de contabilização. Orçamento financeiro, autorizações,
STOP, schemas científicos e evidências históricas conservam seus contratos.

O adaptador valida o teto no corpo serializado. Uma rota live precisa
demonstrar a capacidade aplicável antes da geração. O recibo vincula o teto
solicitado, o efetivo, o parâmetro encaminhado, o término e o consumo
observado. M13 cruza esses dados com a rota, a configuração congelada e a
reserva M12. Com consumo ausente ou contraditório, a resposta fica bloqueada.
Uma interrupção com consumo confirmado é contabilizada sem publicar saída
científica. Este contrato não cria retry nem continuação. O bloqueio para
ChatGPT Luna descrito no ADR-062 permanece em vigor.

### Seleção OmniRoute Luna 20128 — adendo aos ADRs 062 e 063

A seleção AMKL v3 fixa `http://localhost:20128/v1/chat/completions` e
`OMNIROUTE_API_KEY`. Somente `chatgpt/gpt-6-luna` pode ser selecionado para
produção e somente `chatgpt/gpt-5.6-luna` para júri e meta-revisão. A rota
continua remota, com privacidade explícita e sem fallback. Os endpoints e
IDs de planos v2 continuam vinculados às identidades históricas.

A inspeção explícita do catálogo usa GET na mesma autoridade local, verifica
o endereço do peer antes de enviar a credencial e projeta somente os dois IDs
fixos. Catálogo, HTTP 200 e parâmetros serializados pelo LOOP não comprovam
a aplicação do teto no upstream. A rota de assinatura permanece fechada no
preflight e no adaptador. A política e os recibos assinados do Antigravity não
autorizam os Luna e nenhum novo formato de recibo é introduzido.

A seleção v3 declara limites de tokens, chamadas e tempo em vez de herdar
os tetos experimentais do v2. O plano, o ledger e a autorização humana
continuam vinculados. A inspeção dimensiona as duas ordens cegas por jurado,
uma chamada de meta-revisão e até quinze produções por ciclo, sem presumir
cobrança adicional zero. O Markdown e os contratos científicos são preservados.

## ADR-065 — Controle local de geração para OmniRoute Luna

A seleção v4 é opt-in, exclusiva de `chatgpt/gpt-6-luna` para produção e
`chatgpt/gpt-5.6-luna` para revisão no endpoint Luna de localhost:20128.
O perfil comunica o limite efetivo pelo Markdown congelado. O operador aceita
explicitamente a ausência de teto upstream. O cliente omite campos de limite no
wire, limita a leitura HTTP e rejeita saída acima do limite usando a medição
observada. O cancelamento local não assegura interrupção upstream. O M12 debita
todo o uso consistente e mantém uso ausente ou contraditório como `UNCERTAIN`.

A janela é uma declaração para planejamento. A independência de quotas é uma
propriedade não verificada, separada dos grupos científicos do ADR-055. O
isolamento do namespace permanece obrigatório. O gateway deve comprovar no
mesmo canal uma política efetiva, assinada e vinculada ao plano, com modelos,
destino e assinatura fixos, sem fallback, substituição ou retries. A revisão
financeira autoriza até USD 10 de custo incremental total. Cada despacho
exige prova efetiva de um teto em USD aplicável à chamada antes de haver
cobrança, com o mesmo valor da sua reserva M12. A soma das reservas projetadas
deve caber no limite da run. Provas anteriores de assinatura base sem
cobrança incremental continuam válidas para custo zero. A revisão não
habilita cobrança, rota paga ou rotação de contas. Declarações no YAML e
preços estimados do gateway não provam a política efetiva da conta.
O M13 verifica a modalidade, a identidade e os
recibos assinados separadamente da validação de uso. Os perfis históricos
mantêm os contratos e as versões de recibo já aceitos.

### Transporte canônico da seleção v4

O corpo de Chat Completions para a dupla Luna contém somente `model`,
`messages`, `response_format` e `stream`. O construtor comum omite
`temperature` e os limites de saída upstream no perfil v4. O mesmo contrato
de serialização vale para produtores, júri e meta-revisão. A resposta
científica requer uma escolha de assistente com término completo, JSON
válido e uso consistente. O M12 reconcilia uso confirmado mesmo quando a
saída é inválida. Os controles do canal assinado e a verificação M13 continuam
obrigatórios.

O launcher operacional exporta `OMNIROUTE_API_KEY` do caminho absoluto
do `.env` confiável antes de iniciar o runner isolado. A infraestrutura
de inferência lê a variável herdada e usa Bearer no transporte. O
[contrato de transporte Luna](contracts/omniroute-luna-transport.md)
fixa o formato, o procedimento e o alcance dos diagnósticos manuais.

## ADR-066 — Perfil exploratório Luna sem atestação criptográfica

O ADR-065 permanece intacto. Este perfil é distinto, opt-in e selecionado
apenas pela configuração `version: 5`, que congela
`generation_control: luna_exploratory_unattested`. Ele mantém a dupla Luna, a
porta 20128, o transporte v4, os tetos locais de geração, o isolamento, STOP,
zero retries, zero fallback, a validação matemática e a certificação Lean.

**Separação das garantias.** A política assinada do gateway e os recibos
Ed25519 do ADR-062 atestam destino, identidade e custo incremental. O perfil
exploratório não os possui e nunca os afirma. O `OPTIONS` assinado e o recibo
assinado não são exigidos. A identidade é somente reportada: o `model` do corpo
da resposta, que deve ser igual ao ID solicitado, e o provedor do cabeçalho do
gateway, quando existir (se existir, deve ser `chatgpt`). Os recibos M12/M13 registram
`identity_attestation: none` e `cost_attestation: operator_declaration`. A
identidade reportada nunca recebe as garantias da atestada.

**Custo.** O custo incremental observado por chamada é desconhecido e fica
`null` com `cost_status: unknown`. A reserva M12 de cada chamada é uma
contabilidade interna e o ledger a debita por inteiro. Ela não é um limite
financeiro imposto pelo provedor. Os USD 10 são uma autorização máxima do
operador, não uma garantia imposta pelo gateway ou pela assinatura. Um estado
de conta com créditos zero e sem cobrança por uso só entra no plano como
declaração explícita do operador (`operator_financial_declaration`), vinculada
ao hash do plano. O LOOP não a verifica nem a fabrica; sem a declaração
completa o preflight bloqueia com `operator_financial_declaration_missing`.

**Admissão.** O preflight verifica credencial, isolamento, catálogo com os dois
modelos e a declaração do operador. Não consulta política assinada.
Os resultados são rotulados como exploratórios, sem equivalência de evidência
com o perfil v4.

## ADR-067 — Triagem de propostas antes da admissão na síntese

Motivação (evidência, tentativa `attempt-9dcdf875`, plano `b66c62e3…fc3`): uma
única proposta de W41 usou como `target` uma referência em linguagem natural.
A síntese aceitou as cinco propostas e a montagem do candidato lançou
`SynthesisError: target does not exist`, encerrando a tentativa como não
recuperável. O defeito é de validação no pipeline, não de transporte.

**Decisão.** `M7Pipeline.screen_proposals` verifica, somente leitura contra a
árvore do champion, cada operação de cada proposta: `target` é caminho relativo
(`[\w.-]+` separado por `/`, sem `..`, absoluto ou `manifest.json`); `replace`,
`remove` e `annotate` exigem arquivo regular existente; `add` exige alvo
inexistente; valor textual (exceto `remove`); sem sobreposição entre operações
nem entre propostas. Uma proposta inválida é rejeitada inteira, com motivo; as
que dependem dela também. `synthesize(..., rejections=...)` congela a decisão
com `rejected: [{proposal_id, reason}]`, mantém recibo e hash da proposta
rejeitada como evidência e a exclui da ordem de aplicação. A decisão congelada
é reconstruída a partir dos recibos M6 e das rejeições registradas.
`build` repete a triagem sobre as propostas admitidas e falha com
`IntegrityError` se alguma seria rejeitada; a montagem continua atômica. Nada é
inventado nem corrigido: o caminho do agente é aceito ou recusado como está.

**Não muda.** Falhas de integridade (recibo, hash, identidade, dependência
ausente/cíclica, adulteração) seguem terminais. Prompts, papéis, perfis Luna v4
e exploratório, AMKL, Lean, STOP e contratos financeiros ficam intactos.
`decision.effective_operation_count` registra quantas operações efetivas
sobreviveram; zero não é progresso científico e nenhuma métrica o conta como tal.

**Limite conhecido.** `annotate` mantém a semântica anterior (grava o valor no
arquivo-alvo existente). Alterá-la exige decisão própria.

## ADR-068 — Alinhamento do objetivo científico e dos contratos de produção

Motivação (evidência, tentativa `attempt-9dcdf875`): os quatro agentes de
produção responderam "sem alteração" ou editaram uma frase. Os prompts não
continham o objetivo científico; o `target` das operações era uma `string`
livre; `annotate` sobrescrevia o arquivo-alvo; e a configuração ativava
apenas W11, W31, W41 e W51 (W32 e W33 em FREEZE), sem alvo formal para
produzir. Três defeitos, nenhuma mudança de arquitetura.

1. **Objetivo e responsabilidade.** `scientific_brief.compile_brief` acrescenta
   ao prompt roteado de todo worker `agent-proposal` um resumo determinístico:
   objetivos registrados na política matemática (texto do manuscrito, âncora e
   especificação formal aprovada, rotulada como "não é resultado"), a
   responsabilidade do papel (`config/roles` e as constantes AMKL de produtores
   e revisores), o estado (ciclo, publicação anterior) e o contrato de saída. É
   função pura de insumos congelados; não carrega resultados, estratégias nem
   lemas, e não depende de nenhum problema. Os prompts imutáveis e seus hashes
   não mudam. Em tentativa AMKL real, os produtores W31–W33 e os revisores
   W21/W22 são ativos desde o ciclo 0 (`_impact_roles`); os demais
   departamentos mantêm o foco único do planejador. Alvo formal e
   `source_claim` continuam declarados na configuração AMKL (mecanismo já
   existente), nunca no código.
2. **Semântica de `target`.** Caminho relativo à árvore do candidato, listado
   ao agente: `replace`/`remove`/`annotate` exigem arquivo de texto existente
   em `latex-source/` ou `evidence/`; `add` exige alvo inexistente sob essas
   raízes. Frases, referências de página, ids de claim e locators do
   blackboard são rejeitados. A triagem do ADR-067 usa a mesma função
   (`candidate_edit_scope`), de modo que o anunciado é exatamente o admitido.
3. **`annotate`.** A semântica original gravava o valor sobre o arquivo-alvo,
   destruindo-o. Passa a acrescentar o valor, com `proposal` e `role`, a
   `evidence/annotations/<alvo>.md`, preservando os bytes do alvo; o namespace
   é reservado e some da lista de alvos editáveis.

**Não muda.** AMKL, Lean, perfis Luna, controles financeiros, schemas, STOP,
prompts imutáveis. **Efeito conhecido, não alterado:** o gate duro
`correctness_math` exige certificação Lean do claim solicitado por W22; sem ela
o ciclo termina `gates_failed`. Três ciclos só ocorrem se cada ciclo certificar.

## ADR-069 — Conformidade estrutural e tolerância a falhas individuais

Motivação (evidência, `attempt-86db7028`): W32 devolveu um item de
`requested_validations` com mais de 128 caracteres. A chamada foi reconciliada,
mas `InferenceOutputError` encerrou toda a run após 2 chamadas. W31 e W32
também condicionaram o trabalho a uma certificação Lean prévia e não tentaram
nenhuma prova.

1. **Contrato derivado do schema.** `schema_contract.describe_schema` renderiza
   em prosa o schema que o validador aplica: campos de
   `agent_proposal_model_schema` (os do modelo, incluindo `lean_proofs` só
   quando o validador o inclui) com os limites do schema canônico, que também
   é aplicado. Campos obrigatórios/opcionais, tipos, enums, comprimentos,
   cardinalidades, objetos aninhados, `oneOf` e propriedades extras proibidas
   saem do schema; nenhum limite é escrito à mão. O brief acrescenta as regras
   semânticas que o schema não expressa (alvo de `target`, `unified_diff` não
   aplicado). Nenhum limite foi ampliado.
2. **Falha individual versus sistêmica.** `InferenceSchemaRejected` (subclasse
   de `InferenceOutputError`) é levantada somente depois que o recibo
   `schema_invalid` foi persistido e reconciliado: consumo contabilizado, bytes
   e hash preservados. O executor roteado marca apenas o papel como `FAILED`
   (`mark_failed`, com recibo e hash na razão), não cria proposta, não repete
   nem repara, e segue com os demais papéis. `consolidate_department` trata
   papéis `FAILED` como liquidados: o pacote lista `failed-role:<papel>` e fica
   `complete` com os sobreviventes ou `no_change` justificado se nenhum
   sobreviveu. Revisores AMKL deixam de esperar um produtor `FAILED`. Falhas de
   backend, identidade, custo, integridade e reconciliação seguem terminais, e
   o gate `correctness_math` não muda (a ausência de certificação reprova).
3. **Responsabilidade pela produção formal.** O contrato compilado dizia que só
   a certificação Lean conta, e os prompts imutáveis pedem proposta
   conservadora e não inferir conteúdo ausente, sem dizer que produtores
   formais devem investigar. O brief de W31–W33 passa a declarar: a
   certificação é consequência da produção, não precondição; ausência de prova
   no manuscrito é tarefa de investigação; resultados parciais podem ser
   propostos; nada é demonstrado sem evidência; não inventar provas nem
   declarar progresso inexistente. Sem soluções, estratégias nem lemas.

**Não muda.** Perfis Luna, controles financeiros, atestação, Lean, transporte,
schemas, prompts imutáveis, limites de chamadas e tokens.

## ADR-070 — Admissibilidade formal e validação integral da entrada

Motivação (evidência, `attempt-024e3647`): (a) os gates `latex_compile_safe`,
`render` e `pdf_valid` falharam porque `gates._entrypoint` só aceita
`article.tex`, `paper.tex` ou `latex-source/paper.tex` e o `source.zip`
continha `triangulos_inteiros_artigo_base.tex`; (b) as três provas Lean de
W31–W33 foram inelegíveis porque `lean_proofs[].locator` e `.claim` não eram
elementos de `evidence_locators`/`affected_claims`, regra que só existia no
código de admissão.

1. **Entrada.** Originais preservados. Novo diretório de entrada com o mesmo
   PDF e um `source.zip` cujo único arquivo é `paper.tex`, com bytes idênticos.
   Novas configurações `amkl-adr070.json` e `math-policy-adr070.json`: só o
   caminho da âncora e `source_sha256` mudam; `source_sha256` é o
   `single_file_source_hash` do nome novo (o hash da árvore inclui o nome do
   arquivo). Enunciado Lean, revisor humano e texto do claim não mudam. Os
   mesmos mecanismos efetivos dos gates, aplicados à fonte ingerida, aceitam a
   entrada (`control/test_adr070_input.py`), e rejeitam o nome anterior.
2. **Restrições relacionais.** `amkl.evidence.LINKED_FIELDS` é a fonte única do
   par campo→campo da admissão; o código de admissão e o brief a usam. O brief
   lista os identificadores de claim do blackboard e os locators
   `blackboard:<claim>` diretamente reutilizáveis. Proveniência não é
   relaxada nem corrigida.
3. **Produção.** O brief do papel com alvo registrado declara que seu objetivo
   principal é tentar resolver o alvo; resultados intermediários exigem relação
   matemática justificável; lemas triviais não resolvem o problema; prova
   parcial não é certificação do claim. Sem soluções, testemunhas ou lemas.
4. **Concisão.** Os limites continuam vindo do schema. O brief acrescenta que
   `max length` é limite rígido em caracteres, e um esqueleto estrutural
   gerado do schema (`schema_contract.example_skeleton`), sem conteúdo.
5. **Vinculação da certificação (achado do ensaio).** `claim_source.reviewed_sources`
   exige que nada fora da árvore-fonte difira entre campeão e desafiante e que a
   árvore-fonte esteja entre as aprovadas pelo revisor humano. Logo qualquer
   operação de arquivo (inclusive `annotate`, que grava em `evidence/`) torna o
   candidato incertificável e `correctness_math` reprova. O brief passa a
   declarar isso (`claim_source.CERTIFICATION_BINDING`, mesma fonte da regra) e a
   orientar `no_op` para quem não precisa alterar arquivos. O gate não muda.
6. **Orçamento de entrada (achado do ensaio/medição).** A estimativa de entrada
   (bytes) do W31 real foi 32.213 de `max_input_tokens` 32.768. O brief foi
   compactado (W31: 7.054 bytes, menor que os 7.139 anteriores) para que a
   chamada não seja bloqueada antes do despacho; o limite não foi alterado e
   `control/test_adr070_input.py` guarda o tamanho (≤ 7.300 bytes) sobre a
   entrada real.
7. **Ensaio integral** (`control/test_adr070_rehearsal.py`, problema fictício
   P01 em projeto descartável, produtor simulado só com o que o prompt traz):
   ingestão, prompts, schema, proveniência, extração, Lean real, W21/W22,
   admissão em biblioteca descartável, síntese, pdflatex/render/pdfinfo, gates
   e auditoria M13; mais o caso de locator divergente (inelegível, não
   corrigido, run segue) e o caso de edição de arquivo (`correctness_math`
   fail-closed).

**Não muda.** Gates, controles financeiros, atestação, Lean, transporte,
prompts imutáveis, schemas, limites, contenção de falhas do ADR-069.

Ajuste de fixture: com os produtores W32/W33 ativos desde o ciclo 0 (ADR-068), a
fixture de `control/test_amkl_study.py` passou a pré-aprovar também os arquivos
desses papéis na árvore-fonte revisada.

## ADR-071 — Orçamento de entrada: bloco de schema duplicado

**Contexto.** O limite `generation.max_input_tokens` (32.768) é aplicado em
`InferenceRuntime.compile_request` sobre **bytes** UTF-8 (contrato + prompt +
schema de transporte + 512), um majorante de tokens: o W31 real consumiu 8.700
tokens para uma estimativa de 32.213. Reservas financeiras de tokens usam o
mesmo valor. A estimativa do W31 deixava 1,7% de folga.

**Decisão.** Em geração gerenciada, o prompt compilado deixa de repetir o
schema-envelope completo de `AgentProposal` (3.219 bytes, último bloco do
prompt), pois o transporte já envia o schema estrito do payload como
`response_format`. A troca só ocorre se o bloco for exatamente o envelope
canônico (`DualExecutionController._without_embedded_schema`); qualquer outro
conteúdo é mantido. Nada que o modelo pode emitir ou que é validado muda.
Limites, modelos, gates e plano (hash inalterado) não mudam.

**Medição (cycle 0, bytes).** W31 32.213→~28.994; W32/W33 ~31.2k→~28.0k;
W21/W22 ~25,8k; W11/W41/W51 ~23,1k. Risco residual: extratos formais
(revisores) e visão AMKL da biblioteca (ciclos ≥1) crescem com o conteúdo e não
têm limite estático abaixo de 32.768; ver relatório do usuário.

**Emenda (autorização do usuário).** `generation.max_input_tokens` do perfil
exploratório passa de 32.768 para **49.152** (bytes, majorante de tokens;
49.152 + 32.000 de saída ≤ 82.768 de contexto). Limites de saída, USD 10, 66
chamadas, timeouts, modelos, gates e ciclos não mudam. Reservas recalculadas
por `_generation_schedule` (valores exatos, 3 ciclos): por papel 390.912, por
departamento 1.858.560, por modelo 5.143.680, por ciclo 2.538.688, total
7.616.064 (antes 292.608 / 1.367.040 / 3.669.120 / 1.817.792 / 5.453.376).
**Identidade do código.** O plano só vinculava entradas (config, políticas,
fonte), não o código. Planos configurados passam a registrar
`implementation_sha256` (árvore `article_loop`, scripts do runner/estudo, isolamento
de gateway e launcher) e o preflight, chamado antes de toda execução, recusa
divergência. Planos anteriores não têm o campo e não mudam.

## ADR-072 — Verificação de disponibilidade do OmniRoute

**Contexto.** A tentativa `attempt-9ecf26db…` foi bloqueada 57 ms após a
admissão da primeira reserva (W31) com `local backend closed the connection`
(`RemoteDisconnected` é classificado como `sent=True`); a reserva ficou
`UNCERTAIN`. O preflight só verificava configuração, não o gateway.

**Decisão.** (1) `runner.preflight` de planos Luna chama
`inspect_luna_catalog()`: GET autenticado em `http://localhost:20128/v1/models`
(credencial `OMNIROUTE_API_KEY` do launcher, nunca registrada), HTTP 200, JSON
válido, ambos os modelos Luna presentes; sem catálogo `listed`,
`configuration_ready` é falso e `run` recusa. (2) Antes de **cada** reserva,
`InferenceRuntime.execute` chama `backend.gateway_status(target)` (Luna);
se não for `listed`, registra o evento `gateway_unavailable`, não abre reserva,
não despacha (`InferenceBackendError sent=False`) e a execução termina bloqueada
de forma controlada. Sem retry, sem fallback. Um gateway que cai entre essa
verificação e o POST continua produzindo `UNCERTAIN` (não há como evitar a
corrida). Estados do catálogo: `listed`, `unreachable`, `timeout`,
`http_error`, `invalid_catalog`, `missing_or_ambiguous_model`,
`credential_missing`.

**Seleção explícita para novas tentativas Luna de início direto.** Quando
o catálogo retornou `invalid_catalog` antes do despacho, apesar de listar
os modelos no pré-voo, o operador autorizou o POST direto. A opção
`prepare --skip-luna-catalog` grava `skip_luna_catalog: true` no plano
vinculado ao evento de autorização. O pré-voo registra
`gateway_catalog_check: skipped_by_plan`. O runner omite o GET tanto no
pré-voo quanto antes da reserva. As verificações locais de credencial,
isolamento, rota, schema e orçamento precedem o POST. A resposta segue a
validação de identidade, uso e estrutura. Falhas após despacho seguem o
tratamento de incerteza do ledger. O plano mantém zero retries e nenhum
fallback. A ausência da opção mantém as duas checagens de catálogo.

**Não muda.** Contratos científicos, limites de entrada/saída, modelos,
política financeira, perfil exploratório, ADRs anteriores, artefatos de
tentativas anteriores. Testes: `control/test_adr072_gateway_availability.py`.

## ADR-073 — Papéis editoriais respondem somente `no_op`

**Contexto.** A tentativa `attempt-9efcad9c` (plano 52c25357…) concluiu 8
chamadas sem falha operacional e parou em `SynthesisError: blocked department
cannot synthesize`. O M6 marca um departamento `blocked` quando há proposta
técnica (`technical_effect_possible` com operação diferente de `no_op`) sem
`dependency_review` aprovada pelo S20; W22 (S20) e W33 (S30) propuseram
`annotate`. A orientação em prompt para usar `no_op` não foi garantia, e toda
operação de arquivo já tornava o candidato incertificável (ADR-070).

**Decisão.** Sob AMKL com política matemática congelada
(`config/amkl.json` e `config/math-evidence-policy.json`), o schema de payload
do modelo para W11, W21, W22, W33, W41 e W51 admite apenas a variante `no_op`
de `patch_or_operations`; W31 e W32 conservam o schema completo, e W33
conserva `lean_proofs`. O brief desses papéis substitui o contrato de edição
por um contrato `no_op`, preservando a vinculação de certificação. O ensaio com
artigo sintético (sem política matemática) não muda. Nenhum gate, limite de
saída, modelo, política financeira ou regra do M6 é alterado. A restrição é
validada tanto no schema enviado quanto na composição canônica.

**Testes.** `control/test_adr073_editorial_no_op.py`; fixtures de integração
ajustadas para que somente os autores de prova editem arquivos.

## ADR-074 — Separação entre produção formal e edição de arquivos

**Contexto.** Na tentativa `attempt-28c72eb5` (plano 73474f79…) os papéis
editoriais responderam `no_op` (ADR-073), mas W32 propôs `add` em
`evidence/generalization.md` com `technical_effect_possible=true`. Sem
`dependency_review` do S20, o M6 marcou S30 `blocked` e a síntese recusou o
ciclo 0, apesar de W31 ter produzido um lema válido (`a ≤ 839`).

**Decisão.** Sob AMKL com política matemática congelada, W31, W32 e W33 também
admitem somente a variante `no_op` de `patch_or_operations`, no schema enviado
ao modelo e na composição canônica. `lean_proofs`, lemas, demonstrações,
resultados intermediários, investigação e generalizações justificadas
continuam nos campos próprios (`lean_proofs`, `scope`, `evidence_locators`,
`risk`, `requested_validations`). O brief dos três papéis orienta a levar a
matemática a esses campos e nunca a operações de arquivo.

**Não muda.** M6, certificação Lean, admissão, concordância de W21/W22, gates,
modelos, limites, orçamento e Condição C. Uma generalização sem prova não gera
extrato e não é admitida. Testes: `control/test_adr074_producer_no_op.py`;
fixtures de integração sem edição de arquivos por nenhum papel.

## ADR-075 — Integridade das dependências e conformidade dos revisores

**Contexto.** Três tentativas reais pararam em regras relacionais que o modelo só
conhecia em prosa. `attempt-d3a6e3fe`: W11 declarou `dependencies=["S20"]` e a
síntese recusou. Em `9efcad9c`, `28c72eb5` e `d3a6e3fe`, W21 não emitiu decisão
de escopo: o formato `amkl:scope-json:` só aparecia como texto dentro da visão
materializada. Em `28c72eb5`, W22 escreveu a decisão como sufixo do locator
(`…#extract=<id>:approved`) e ela foi ignorada em silêncio. W21 recebeu a mesma
visão que W22, com todos os extratos e identificadores.

**Decisão (perfil científico: AMKL com política matemática congelada).**
- `dependencies` passa a ser preenchido pelo protocolo com lista vazia: nenhum
  papel conhece identificadores de propostas do mesmo ciclo. Dependências entre
  lemas (`lean_proofs[].dependencies`) e a validação da síntese não mudam.
- `requested_validations` é do protocolo: somente W22 gera o pedido canônico
  `correctness_math`, que acrescenta obrigação e não aprova nada (texto livre de
  outro papel com esse valor interromperia o M8).
- `affected_claims` dos revisores é do protocolo (claims do ciclo); dos demais,
  limitado por `enum` aos claims do run.
- W21 e W22 recebem o campo obrigatório `scope_reviews`, uma entrada por extrato
  elegível, com `approve`, `reject` ou `abstain` e motivo. Abstenção e ausência
  não são decisão; resposta sem o campo é rejeitada (ADR-069). A concordância
  dos dois revisores e a certificação Lean não mudam.
- Uma resposta pode repetir o valor do protocolo; outro valor é rejeitado.

**Restrições que continuam em prosa.** `lean_proofs[].locator` ∈
`evidence_locators` e `claim` ∈ `affected_claims` (violação torna só aquela prova
inelegível); fidelidade da formalização e mérito matemático.

**Testes.** `control/test_adr075_review_contract.py` (formas observadas nas
respostas reais) e `control/test_adr070_rehearsal.py` (caminho completo com Lean
real até a admissão; rejeição, abstenção e ausência não admitem).

## ADR-076 — Leitura segura dos journals M2 e M6

Os leitores de journals do PR 55 fechavam lacunas de contenção, tipo de
arquivo e tratamento de registros inválidos. A consolidação recupera essas
verificações nos leitores atuais de M2 e M6. Caminhos relativos a uma raiz
validada são abertos por componentes, sem seguir symlinks. A leitura verifica
o tipo do descritor, usa somente arquivos regulares e percorre as linhas do
JSONL. O M12 e o leitor de logs rotacionados usam a mesma abertura em fluxo.
Ausência de journal continua representando estado inicial. Erros reais
de I/O continuam falhas. UTF-8, JSON, aninhamento e hash malformados são
reportados como erros do respectivo leitor. O bootstrap M6 valida o descritor
do PDF antes de calcular seu hash.

Formatos, hashes canônicos, vínculos M3, transições, idempotência e
projeções de replay permanecem os do código Luna. O PR 55 fica disponível
como origem das alterações e do material de CI e fuzzing.

## ADR-077 — Prazo e orçamento efetivos no runner configurado

O snapshot original tinha verificações úteis de paridade entre plano,
configuração e ledger. O runner vincula o prazo efetivo do orçamento de
geração ao plano e compara, antes de consultar o backend, prazo, tokens,
chamadas, ciclos e os limites de geração declarados. Uma substituição de prazo
em `generation_budget` só pode reduzir o teto vigente. A agenda verifica a
soma de timeouts quando a redução é explícita, além das verificações Luna já
aplicadas. Limites financeiros, destinos, retry e política de contabilização
continuam regidos pelos mesmos contratos.

Na admissão configurada, o prazo absoluto que chega ao ledger e ao marcador
de início é limitado pela janela humana e pelo prazo congelado. A admissão
material conserva a exigência de janela integral. Fora dos perfis Luna com
teto explícito, a autorização de token padrão é limitada também pelo total
do ledger. A recuperação continua subordinada ao prazo registrado e às
regras existentes de extensão e reconciliação. A continuidade entre ciclos
exige a auditoria de entrega M13 bem-sucedida.

## ADR-078 — Adaptação local das respostas às etapas

O texto extraído pelo adaptador de transporte passa pelo decodificador e pelo
compositor do schema solicitado pela tarefa. O decodificador aceita somente
um objeto JSON, diretamente ou dentro de um único bloco Markdown `json` sem
texto externo. Chaves repetidas, JSON ilegível e conteúdo fora do contrato
continuam rejeitados. O schema canônico do arquivo segue obrigatório.

Workers preservam a composição de `AgentProposal`, incluindo as projeções
de provas e revisões AMKL. Júri e meta-revisão preservam seus envelopes
confiáveis e a ordem cega. O smoke oficial de S10 passa a pedir apenas
`status`, `no_change_justification` e `evidence_locators`. Como esse smoke
admite somente uma tarefa, o pacote tem listas de filhos vazias e status
`no_change` ou `blocked`. A identidade e o horário vêm da tarefa validada.
A consolidação do ciclo continua derivando pacotes dos receipts dos workers.

Na entrega ao workspace ou ao avaliador, o documento durável precisa
corresponder ao receipt e ao schema de destino. Propostas e pacotes usam
nomes de arquivo fechados. A adaptação preserva os bytes originais para
hash e contabilização. A mesma chamada, política de transporte, autorização
e admissão continuam regidas pelo contrato da tentativa.

## ADR-079 — Início direto e remoção dos tetos financeiros

Novas tentativas de qualquer provedor usam admissão direta e dispensam
tetos e reservas monetárias. A rota OmniRoute Luna v6 usa identidade
reportada, sem declaração financeira e sem assinatura de política ou de
recibo. Valores desconhecidos são representados como nulos no recibo e na
auditoria. Valores reportados continuam sendo dados contábeis.

No perfil Luna v6, os workers usam `chatgpt/gpt-6-luna`. Os três jurados
cegos e o meta-revisor usam `chatgpt/gpt-5.6-luna`, em grupo de independência
distinto do grupo de produção.

O comando `run` para uma nova tentativa inicia o procedimento de admissão
sem flags de aprovação ou entrega manual do hash. O runner registra a
identidade do plano e aplica a janela técnica congelada, os limites de
tokens e chamadas, STOP, privacidade, autenticação e isolamento. O evento
M12 identifica a admissão como proveniente do comando de início.
Configurações e evidências anteriores conservam a interpretação da versão
em que foram escritas.

## ADR-080 — Esforço formal e submissão do alvo antes da revisão

W31–W33 devem priorizar as obrigações do alvo. Quando um caminho
estagnar, devem tentar uma abordagem materialmente diferente dentro da
mesma chamada. A proposta vincula lemas auxiliares a obrigações concretas e
registra, em `scope`, a lacuna e o próximo passo verificável. Em ciclos
posteriores, o papel consulta o histórico formal disponível.

Uma tentativa AMKL avulsa com política matemática e contabilidade sem
teto encerra antes de S20 quando falta uma prova candidata para qualquer
alvo registrado. A checagem usa somente os extratos elegíveis do papel e
do claim atribuídos. A correspondência pode vir do enunciado registrado
ou da identidade do tipo elaborada pelo Lean no ambiente congelado. A
comparação de tipo não certifica o termo da prova. Revisão de escopo e
certificação Lean continuam necessárias para avançar. Propostas e recibos
já emitidos permanecem no estado original; a tentativa não repete chamadas.
Estudos registrados mantêm o protocolo próprio.

## ADR-081 — Contexto da revisão de escopo

A vista de W21 e W22 inclui o enunciado integral de cada extrato, seu papel,
claim, locator e nome. O identificador continua sendo calculado sobre o
extrato completo. A decisão de escopo vincula-se a esse identificador.
O termo de prova e suas dependências ficam nos recibos dos produtores e
seguem dali para a verificação Lean. Essa projeção evita consumir a janela
de contexto do revisor com termos que ele não verifica.

## ADR-082 — Revisão das entregas de W31–W33

Uma tentativa AMKL avulsa na rota OmniRoute Luna pode congelar até duas revisões por produtor
formal. Uma resposta aceita pelo transporte e reconciliada ainda precisa
demonstrar a obrigação formal para ser entregue ao M6. O papel responsável
deve certificar os tipos dos seus alvos, e os colaboradores ativos devem
entregar pelo menos um lema verificável no escopo. A devolutiva é uma nova
tarefa de inferência sobre o mesmo papel e contexto, com uma nova identidade
de chamada. Ela consome os limites de chamadas, tokens e tempo do plano.

Preservar rascunhos, recibos e uma cadeia que indique a entrega final. A
auditoria M13 deve conferir essa cadeia com a proposta efetivamente
entregue. Falha de transporte, schema inválido, consumo incerto, STOP e
limites técnicos conservam suas regras. Se as revisões se esgotarem, encerrar
com o bloqueio formal registrado. A verificação antecipada usa o mesmo
Lean e as mesmas dependências que a admissão posterior.

O plano cooperativo de início direto pode selecionar `formal_revisions: 3`.
Nesse modo, uma proposta inicial rejeitada pelo Lean ou inelegível para o
alvo fica apenas na evidência. O mesmo produtor recebe três chamadas
novas, com estratégias distintas e orientação derivada dos diagnósticos
sanitizados, sob a tarefa e o alvo originais. Cada arquivo é verificado
integralmente. Ao encerrar o lote, o runner entrega ao M6 a primeira das
três propostas que satisfizer a obrigação. Se nenhuma passar, encerra com
o bloqueio formal registrado. O plano reserva espaço no teto de chamadas
para os lotes dos três produtores e uma rodada adicional de júri. Os
limites de tokens, tempo, concorrência e incerteza de transporte continuam
a ser aplicados em cada admissão. A cadeia de versão 2 registra os recibos
em ordem, incluindo a seleção. O M13 confere a cadeia com o ledger e com
a entrega admitida. Planos com até duas revisões conservam a regra
sequencial e suas cadeias de versão 1.

## ADR-083 — Composição de provas em S30

Uma tentativa cooperativa congela três obrigações sobre o mesmo claim.
W32 e W33 provam seus próprios enunciados antes de W31. O runner verifica
os dois termos no Lean, guarda a evidência local e entrega a W31 apenas
os nomes, os enunciados e os IDs das dependências certificadas.
O termo de W31 precisa usar as duas declarações no Lean. A conferência
antecipada não publica a biblioteca. W21 e W22 ainda revisam o escopo, e
a publicação canônica admite os lemas em ordem de dependência.

O P2520 usa duas obrigações auxiliares. W32 deve construir uma lista
exaustiva sem duplicatas. W33 deve provar a existência de máximo e a
caracterização de todos os maximizadores para uma lista finita não vazia.
A auditoria confere a entrega dos dois certificados e seu uso por W31.

## ADR-084 — Apoio local para a enumeração do W32

Uma tentativa cooperativa pode congelar um arquivo de apoio para W32. No
P2520, ele contém um lema de limites recuperado de um recibo Lean e a
construção verificada da lista finita, condicionada a esses limites.
O modelo recebe as assinaturas e monta a aplicação para seu alvo. O
compositor inclui os dois termos locais na proposta canônica. O Lean
verifica o termo resultante no ambiente normal, antes da entrega ao M6.

O apoio é vinculado ao plano por hash e fica restrito a W32. A produção
recebe termos de prova locais. W21 e W22 continuam revisando os extratos e
W33 e W31 mantêm as obrigações cooperativas e a verificação de dependências.

## ADR-085 — Apoio local para máximo e empates no W33

O W33 pode receber dois lemas locais congelados no plano. O primeiro
fornece um máximo atingido numa lista não vazia. O segundo prova que o
filtro por igualdade com esse valor preserva a ausência de duplicatas e
caracteriza todos os empates. O W33 compõe os dois lemas. O Lean verifica o
enunciado integral antes de liberar o resultado para W31.

## ADR-086 — Apoio local para a composição do W31

O W31 pode receber dois termos locais congelados no plano. Para P2520, o
primeiro prova que uma enumeração completa contém o triplo admissível
\((630,840,1050)\). O segundo aplica a maximização à lista não vazia
e reúne classificação, máximo e empates no enunciado registrado.

O prompt indica a aplicação aos nomes efetivos de W32 e W33, já certificados
na tentativa corrente. A proposta do W31 declara os dois IDs de dependência.
O compositor inclui o apoio local no termo, e a checagem Lean e a auditoria
M13 verificam a composição e o uso dos dois lemas. A revisão de escopo e
os gates continuam a reger a admissão e o despacho para avaliação.

## ADR-087 — Solução explícita e prova na avaliação cega de P2520

Uma tentativa cooperativa de P2520 pode congelar no apoio do W31 a revisão
do manuscrito e o termo local da solução explícita. O enunciado registrado
mantém a composição com W32 e W33 e exige também a classificação concreta,
o máximo e a caracterização da igualdade. Após validar a saída do modelo,
o compositor associa a revisão congelada à proposta do W31. O merge normal
continua responsável por publicar o candidato. A política registra ambos
os hashes de fonte, mantendo a âncora e a verificação integral da fonte.

Na avaliação cega dessa tentativa, o júri recebe as declarações Lean em
ordem de dependência e a projeção do recibo verificado, vinculadas ao
conteúdo apresentado sob o identificador neutro. A projeção exclui papéis,
identidades, caminhos internos e estado de versão. Cada lado apresenta sua
fonte LaTeX principal, sem anexar as cópias de extração do PDF. A prova é recuperada
das propostas admitidas e conferida contra o hash de entrada do recibo
Lean. O júri mantém a avaliação independente da solução e do manuscrito.

A enumeração finita usa subprovas fechadas com `decide +kernel`. A
gramática do verificador admite somente essa opção positiva de `decide`.
As declarações auxiliares são verificadas separadamente pelo kernel. A
checagem de cada declaração tem um teto fixo de 1.000.000 heartbeats.
O sandbox mantém os limites de tempo, CPU, memória e tamanho de saída,
e o verificador segue fixado no ambiente da nova tentativa.

O perfil isolado de P2520 declara até 49.152 unidades na estimativa
conservadora de entrada para acomodar as declarações e o recibo no júri.
O limite técnico por ciclo de 2.538.688 tokens cobre a reserva calculada
para esse perfil. A janela de contexto e os limites globais, de despacho,
concorrência e saída continuam regidos pelo plano.

## ADR-088 — Revisão inicial antes da produção formal

Experimento histórico. O ADR-090 retira essa opção de novas tentativas.

Uma tentativa cooperativa avulsa pode congelar `editorial_first` para
executar S10, S40 e S50 antes de S30. Os especialistas formais recebem
uma projeção curta dos escopos das propostas editoriais já recebidas, como
dados de contexto sujeitos ao mesmo controle do despacho. O manuscrito
continua sendo o champion imutável do ciclo até o merge canônico.

S30 preserva W32 → verificação → W33 → verificação → W31. S20 revisa
depois dos três e antes da síntese, como exige o ADR-083. No modo
`editorial_first` não se aceitam arquivos de apoio do P2520. A orientação
de produção e a devolutiva de revisões referem-se aos alvos registrados
na tentativa, sem a estratégia de enumeração daquele problema. Sem a
opção, permanece a ordem e o contexto originais.

Os ADRs 070 e 074 seguem aplicáveis à publicação. O modo não admite
edições de fonte sem aprovação integral nem registra aprovação de uma
fonte que ainda não existe.

## ADR-089 — Apêndice reproduzível a partir de provas certificadas

Por escolha do operador, uma tentativa cooperativa avulsa de um ciclo pode
habilitar `certified_appendix` na política matemática congelada. A base é
um único `paper.tex`, fixado por hash, com uma âncora que é a renderização
literal do alvo Lean já enunciado no manuscrito. A identidade
`program:lean-statement-anchor-v1` identifica essa checagem de
correspondência literal e não representa revisão humana do texto.

Com W32, W33 e W31 admitidos no AMKL, o merge M7 insere antes do final do
documento apenas a renderização determinística das declarações e termos
que fazem parte do recibo composto. Propostas continuam `no_op` para
arquivos. Os gates de proveniência e matemática reconstituem o apêndice
pelos recibos e exigem a mesma fonte integral, a mesma âncora e igualdade
de todos os outros arquivos. O primeiro ensaio registrou aprovação
matemática, mas o gate de proveniência tratava o LaTeX como arquivo
intocado. A verificação da exceção exige a reconstrução exata antes de
considerar `paper.tex` uma alteração autorizada.
Nenhum texto livre do modelo se transforma em LaTeX executável. O júri
cego usa a projeção formal do ADR-087. A regra geral de hashes de fonte e
a política de decisão permanecem aplicáveis fora desse modo.

A revisão S20 distingue a proposição literal do manuscrito (W31) e as
extensões estipuladas nos alvos auxiliares (W32 e W33). Para os auxiliares,
confere a correspondência com o alvo, as hipóteses e a relação com a
proposição. A ausência do lema novo no texto inicial não é uma falha de
escopo. A revisão pode rejeitar ou abster-se e a publicação do apêndice
exige todos os certificados admitidos. Essa distinção corrige o bloqueio
observado quando uma generalização verificada foi revista como se fosse
uma transcrição do texto inicial.

## ADR-090 — Agenda M5 e despacho canônico M6

O runner AMKL deriva o impacto do claim corrente pelo blackboard. Alvos
formais explícitos entram na agenda e a cobertura de escopo de S20 é
incluída no planejamento quando há produção formal ou reativação
formal prevista. M5 aplica as regras de cobertura do primeiro ciclo,
os limites e os modos `RUN`, `CHECK`, `SHIFT` e `FREEZE`. O catálogo de
papéis e o contrato da rotina de smoke continuam regidos pelos ADRs
021, 022 e 042. No runner AMKL, este critério substitui a lista fixa de
produtores do ADR-068.

M6 usa o mapa vinculado ao ciclo por hash. M00 admite os departamentos
ativos e cada subgerente admite apenas seus trabalhadores ativos.
Departamentos congelados rendem um pacote local `no_change`, sem tarefa
nem chamada. A ordem do runner AMKL é S30 → S20 → S10 → S40 → S50.
No perfil cooperativo, S30 mantém W32 → Lean → W33 → Lean → W31, e
o pacote de S30 é consolidado após a revisão de S20. Propostas que
exigem revisão permanecem sujeitas à evidência já exigida pelo M6.

`editorial_first` não é mais opção de início. Planos que o registraram
continuam legíveis para inspeção histórica, sem redespacho. O ADR-089
continua disponível com cooperação formal e fonte ancorada em ciclo
avulso, sem apoios de prova congelados e sem mudar a agenda.

## ADR-091 — Destino das provas e entrada do ciclo seguinte

Uma entrega de W31, W32 ou W33 nomeia uma prova candidata no escopo da
vista AMKL. A verificação preliminar cooperativa entrega a W31 apenas
auxílios ligados aos recibos aceitos de W32 e W33. S20 conserva a revisão
independente por W21 e W22. A passagem a M7 exige a admissão de cada um
dos três alvos cooperativos. Se algum faltar, a publicação AMKL preserva
os extratos, revisões e resultados disponíveis, e o despacho termina com
o papel bloqueado identificado antes da construção do challenger.

Rejeição pelo Lean exclui o termo do conjunto certificado. Recibos,
propostas e investigações continuam disponíveis para inspeção. Uma revisão
formal prevista no plano submete uma proposta com identidade de chamada
própria. Indisponibilidade ou incerteza do verificador mantém o tratamento
fail-closed do ledger formal. A orientação cooperativa usa as atribuições
congeladas na vista. As instruções específicas do P2520 só se aplicam ao
papel que recebeu o apoio correspondente.

Com M10 aplicado e M13 conferido, a continuação opera sobre o ponteiro
vigente do Champion. `PROMOTE` aponta para o novo manuscrito.
`ARCHIVE_PARETO`, `REJECT`, `CONTINUE_UNCHANGED` e
`REFOCUS_AND_CONTINUE` conservam a base. Para as duas ações explícitas
de continuação, M13 verifica o documento `next-cycle.json`, a evidência
da decisão e o hash do Champion mantido. O runner reconhece esse
checkpoint como ciclo concluído. Um ciclo posterior admitido volta a
M5 com a linhagem verificada e a raiz AMKL aplicável. Limites do plano,
STOP e falhas de revalidação continuam
podendo encerrar a tentativa. O apêndice certificado do ADR-089 continua
limitado ao ciclo 0 e precisaria de uma regra de proveniência própria
para expandir apêndices acumulados em ciclos posteriores.

## ADR-092 — Mensagens Luna e nova entrega formal

O perfil de início direto OmniRoute Luna envia duas mensagens, nesta ordem.
`system` contém as instruções do papel e o contrato de geração. `user`
contém a tarefa, o contexto autorizado e os dados da etapa. M6 obtém a
fronteira do prompt a partir dos textos imutáveis verificados. M8 monta as
partes antes de incorporar os dados cegos. A identidade vincula posição,
papel e bytes de cada mensagem. Estimativa, validação de privacidade e
admissão cobrem o par. Os perfis anteriores e os demais backends conservam
a projeção existente. O conteúdo estruturado continua vindo de
`choices[0].message.content`.

Quando Lean rejeita uma entrega cooperativa, o runner conserva o recibo e
o rascunho para auditoria. O mesmo worker recebe de novo a tarefa com a
obrigação em aberto e orientação de sintaxe, sem texto ou termo do
rascunho anterior. A revisão é uma nova chamada no mesmo plano enquanto
houver revisões e orçamento técnico, com reservas anteriores encerradas.
Somente a entrega certificada segue para as próximas etapas, sujeita à
revisão de escopo, aos gates e ao júri. A fonte e o Champion vigente
continuam identificados pelos hashes já exigidos.

A tentativa diagnóstica mostrou uma prova que o kernel aceitou e que a
certificação recusou por argumentos redundantes de `simp`. Após uma
saída bem-sucedida do Lean, o verificador tolera somente diagnósticos de
severidade `warning` cujo tipo é `linter.unusedSimpArgs`. Cada declaração
ainda precisa ter um resultado de kernel válido. Erros de elaboração,
sintaxe fora da gramática, termo incompleto, axiomas e dependências
indevidas continuam bloqueando a admissão. O fingerprint do ambiente
vincula o tipo de aviso tolerado. Um fingerprint anterior que coincida
com o mesmo verificador sem essa tolerância mantém a interpretação anterior.

No apêndice certificado, a orientação de W32 cobre a generalização e a de
W33 cobre a aplicação ou o caso de fronteira. O worker pode submeter um
termo completo para a verificação local, pois a certificação vem depois
da chamada. Uma revisão deve distinguir a ausência de prova candidata
da falta de uso de dependências vinculadas à tarefa.

O suplemento do apêndice repete o par de claim e enunciado atribuído
extraído do plano congelado. O claim identifica a origem do trabalho e
o enunciado identifica a prova atribuída ao papel. Uma revisão solicita
novamente todos os campos exigidos na proposta. Uma resposta inválida
pelo schema continua com a disposição do ADR-069.

## ADR-093 — Verificador Lean do corpus histórico

O corpus AMKL v1 vincula suas certificações à implementação Lean presente
no PR 81. O ADR-087 alterou essa implementação, e a revalidação do corpus
passou a recusar o ambiente antes do despacho. Distribuímos a implementação
do PR 81, byte a byte, para selecionar o ambiente do corpus e de outros
registros com o mesmo fingerprint.

A seleção exige igualdade do fingerprint completo, incluindo a identidade
do compilador, os imports, os axiomas e a implementação Lean. O verificador
do PR 81 conserva sua gramática, teto de heartbeats e tratamento de avisos.
Os prompts descrevem a gramática da implementação selecionada. As políticas
de novos planos continuam usando o ambiente atual por padrão.

## ADR-094 — Diagnósticos Lean estruturados e orientação de revisão em S30

Na auditoria das interrupções de divisibilidade e congruências, 16 de 25
tentativas pararam em S30 por `AMKLTargetSubmissionMissing`. O verificador
Lean já emitia diagnósticos JSON precisos, mas `amkl/verification.py`
descartava essas mensagens em um `ProofRejected` genérico,
`amkl/formal_execution.py` gravava recibos rejeitados sem causa e
`_refine_producer` enviava revisões cegas sobre o prompt inicial, sem
informar o motivo da rejeição nem o histórico estruturado das rodadas
anteriores. Além disso, `verifier_rules` anunciava `rw` e `simp` sem
explicitar que `rw ... at ...` (`Lean.Parser.Tactic.location`), `calc`,
`simpa`, `induction`, `cases` e `match` estão fora da allowlist fechada e
que reescritas em ciclo (como `simp only` sem lemas normalizadores)
esgotam `maxHeartbeats`/`maxRecDepth`.

Para eliminar esse bloqueio sem alterar a fronteira lógica nem o corpus
histórico, `Verify.lean` e `VerifyPR81.lean` permanecem inalterados byte a
byte. `LeanVerifier._results` e `Library._certify` passam a anexar a
`ProofRejected` uma lista limitada (até 8 entradas) e sanitizada de
diagnósticos estruturados (`category` e `detail`), extraídos apenas dos
códigos e categorias determinísticas do verificador, sem reecoar texto
livre ou termos brutos das propostas não confiáveis (preservando a higiene
do ADR-092).

`config/schemas/formal-receipt.schema.json` recebe o campo opcional
`diagnostics`, aceito somente quando `outcome` é `"rejected"`. Recibos
históricos sem esse campo permanecem válidos e intactos; novos recibos
rejeitados persistem seus diagnósticos estruturados no hash canônico e os
propagam também em caso de recuperação por `FormalExecution._recover`.

No laço de S30 (`amkl/operational.py`), `_formal_feedback` diferencia
rejeição Lean com diagnóstico estruturado, ausência de candidato em
`lean_proofs`, dependências faltantes ou desconhecidas e prova certificada
para enunciado diferente do alvo atribuído. `_refine_producer` acumula
apenas esse resumo estruturado por rodada nas revisões seguintes, sem
incluir texto ou termos brutos dos rascunhos anteriores. `verifier_rules`
(sem dicas específicas de problema) e os suplementos de W31–W33 explicitam
os limites reais da allowlist fechada. A ordem cooperativa `W32 → W33 →
W31`, os limites de revisão, o orçamento, a revisão S20, os gates e o
comportamento fail-closed permanecem inalterados.

## ADR-095 — Tolerância de apresentação na promoção e julgamento adicional auditável

A auditoria das 25 tentativas identificou dois bloqueios após a aprovação
dos gates: (1) dois arquivamentos `ARCHIVE_PARETO` (`09edb44d`,
`dbdd87b9`) em que os 13 gates passaram, 3/3 jurados consistentes
escolheram o challenger e a meta-revisão confirmou, mas 1–2 notas `4` em
6 vereditos nas dimensões de apresentação (`format_integrity` ou
`clarity`, saturadas em `5.00` no manuscrito minimalista de entrada)
produziram deltas de `-0.17` a `-0.33` que quebraram `all(delta >= 0)`
apesar de ganhos técnicos acumulados de `+3.84` a `+4.51`; e (2) duas
paradas `REQUEST_EXTRA_JUDGMENT` (`42d97939`, `fa502d06`) em que um
jurado oscilou `correctness_math_pass` sobre o documento de entrada A
entre as ordens A/B e B/A, a meta-revisão reteve a confirmação e o runner
encerrou a tentativa com `status: "stopped"` sem executar o julgamento
adicional previsto em `config/decision-policy.yaml`
(`extra_judgment_limit: 1`).

Para resolver o bloqueio de `ARCHIVE_PARETO` sem relaxar rigor técnico ou
reinterpretar execuções históricas, `config/decision-policy.yaml` ganha o
campo opcional `promotion_presentation_tolerance: 0.35` (com padrão `0.0`
quando ausente, mantendo inalterada a auditoria de tentativas históricas
cujo `decision-policy.yaml` congelado não declara o campo). Quando
habilitada, `_dominates` em `policy.py` continua exigindo `delta >= 0.0`
em todas as seis dimensões técnicas/científicas (`correctness_math`,
`logical_coherence`, `proof_completeness`, `reproducibility`,
`scientific_contribution`, `semantic_precision`), ganho estrito em ao
menos uma delas e ganho líquido total positivo nas oito dimensões; apenas
`clarity` e `format_integrity` toleram queda de até
`promotion_presentation_tolerance` desde que a nota final do challenger
permaneça `>= 4.0`. Tradeoffs reais (como queda de `-1.0`) e qualquer
regressão técnica continuam arquivados em `ARCHIVE_PARETO`, e
`pareto_relation` sobre `versions/pareto/` preserva dominância Pareto
estrita nas oito dimensões.

Para resolver `REQUEST_EXTRA_JUDGMENT` na origem e no fluxo de execução:
(a) `routed_evaluation.py` explicita que `correctness_math_pass` julga a
correção matemática absoluta de cada manuscrito independentemente da
presença de apêndice formal, que um apêndice formal bem estruturado não
penaliza `format_integrity` apenas por extensão e que a meta-revisão
confirma quando há quórum consistente (`>= 2`) com gates aprovados e sem
defeito para veto; (b) `evaluation.py` passa a suportar até
`extra_judgment_limit` rodadas adicionais cegas (padrão `0`) com
`order_seed` incrementado quando uma rodada resulta em `inconclusive`,
publicando a rodada inconclusiva anterior de modo imutável e somente
leitura em `state/evaluations/<run_id>/c{cycle:04d}-inconclusive-r{k}/`
antes de despachar a rodada extra com âncora `extra_judgment=True` no
`BudgetLedger`; (c) `delivery.py` revalida criptograficamente toda pasta
`-inconclusive-r{k}` existente, exigindo `overall_outcome ==
"inconclusive"`, vinculação exata de candidato/gate/seed e contagem
dentro de `extra_judgment_limit`, e exige correspondência 1:1 entre todos
os recibos de avaliação e vereditos publicados (impedindo qualquer
re-rolagem de júri decisivo); e (d) `scripts/local_loopback_full_cycle.py`
habilita `max_extra_judgments: 1` no perfil configurado, verifica folga de
orçamento para um painel completo de 7 chamadas e reservas liquidadas
antes da rodada extra, e audita o checkpoint via
`verify_extra_judgment_checkpoint` quando a tentativa ainda encerra em
`REQUEST_EXTRA_JUDGMENT`.

## ADR-097 — Acervo histórico local

O acervo `arquivo-historico/` organiza registros concluídos por origem e
distingue as evidências publicadas dos pacotes privados da máquina. A
pasta `local/` fica fora do Git. As transferências portáteis preservam
PDFs, ZIPs, logs e manifestos dentro de seus respectivos lotes. Os links
documentais ativos apontam para os novos locais, e o índice mantém os
locators anteriores para consulta histórica.

Tentativas com caminho canônico ou locators absolutos ficam em suas
raízes. Isso preserva a inspeção, a auditoria e os vínculos do M6 e M13.
O acervo aponta para esses registros sem criar symlinks nas raízes de
execução. Checkouts de diagnóstico com dependências locais ou possíveis
arquivos sensíveis também permanecem em custódia no local original.

O runner, os diretórios operacionais, as entradas, o corpus e as fixtures
conservam seus caminhos. A aceitação M13 offline gera uma nova evidência
sintética no acervo e verifica publicação e proveniência de ponta a ponta.

## ADR-098 — Operação independente do acervo

O README e o runbook descrevem preparação, entradas, perfis, preflight,
início autorizado, STOP, inspeção e auditoria. Os contratos, configurações,
prompts, exemplos usados pelos runners e o histórico de sessões mantêm
seus caminhos. O plano de desenvolvimento, o contexto gerado, o
inventário de checkpoint e os handoffs históricos ficam no acervo.

O preflight operacional usa os arquivos de configuração e contratos
ativos. A Central identifica o checkout pela raiz e pela configuração
canônica, sem exigir o plano histórico. As ferramentas de manutenção
continuam publicando o contexto e o inventário no acervo. Uma cópia do
projeto sem acervo deve passar pelo preflight e concluir um ciclo offline.

## ADR-099 — Seleção de modelos Luna por papel

Uma nova tentativa Luna pode receber um JSON com um ID exato `chatgpt/<modelo>`
por worker, jurado e meta-revisor. O runner compila os 19 campos no perfil de
início direto, valida o plano de geração e congela as rotas no preparo. O JSON
é entrada de preparação e não é consultado novamente no início da tentativa.
As seleções YAML anteriores continuam aceitas.

A seleção autoriza somente o modelo do papel no plano. O catálogo autenticado
confere os IDs selecionados. Quando exigida, a política assinada confirma o
conjunto congelado de modelos, e o recibo confirma o modelo exato do despacho.
Os grupos de independência derivam do ID, agrupando variantes que diferem
somente no sufixo de esforço. Produção e avaliação devem ser disjuntas em
todos os papéis. O roteador valida a referência de avaliação contra o conjunto
inteiro de produtores quando a tentativa usa vários alvos de produção.

A fronteira continua sendo o gateway isolado em loopback, com upstream
ChatGPT, saída estruturada, identidade, privacidade, orçamento, STOP e
reconciliação do perfil. Seleções editadas durante a execução só podem ser
usadas na preparação de uma nova tentativa.

## ADR-100 — Terminal interativo e parada ao concluir ciclos

`loop-primer` usa a mesma tentativa isolada do runner. A chave digitada com
eco desativado fica no processo e no ambiente dos filhos do gateway; não entra
em argumentos, configuração ou artefatos. A confirmação `INICIAR`, depois do
resumo do plano preparado, inicia `run` com o SHA-256 desse plano. O catálogo
autenticado e as demais pré-condições são os do ADR-099. O terminal usa os IDs
do catálogo de seleção local como opções e mantém os 19 papéis configuráveis.

O `cycle_policy` congelado define um limite opcional de ciclos completos e um
limite opcional de ciclos consecutivos sem `PROMOTE`. M13 valida o ciclo antes
de incrementar a contagem. A promoção zera a sequência. Um ciclo bloqueado,
interrompido ou sem conclusão auditada não incrementa as métricas. O runner
publica uma projeção atômica vinculada ao plano e ao evento M10 e só então
decide se pode planejar o próximo ciclo. A interface acompanha essa projeção.

Limite em branco remove o teto por contagem, mantendo o orçamento técnico de
uma janela do perfil v6. Para uma contagem finita maior que três, os limites
cumulativos de tokens, chamadas e tempo crescem em blocos explícitos de três
ciclos. O teto por ciclo, a concorrência, os retries e os demais controles
continuam aplicáveis. O resumo exibe o envelope técnico antes do início.
Esgotar a janela técnica ou obter um bloqueio científico encerra a tentativa
pelas regras existentes. A execução não renova orçamento, não retoma uma
tentativa e não inicia outra automaticamente. Planos antigos mantêm seus
limites e seu formato.

O terminal pode reaproveitar `OMNIROUTE_API_KEY` do ambiente ou uma declaração
literal do `.env` local, com escolha explícita. O terminal grava somente os
modelos e os limites de ciclos no preset local. Diagnósticos estruturados de
credencial ou modelo devolvem a interface à seleção correspondente. Uma
recusa após o POST continua sujeita à contabilização `UNCERTAIN` do runner.
Corrigir o campo prepara outra tentativa, com novo plano e nova confirmação
`INICIAR`. Nenhum erro científico, de integridade ou transporte é tratado
como autorização para reexecutar.

## ADR-101 — Formalização pelo ALBERT

O modo ALBERT usa uma instalação local e fixa o SHA-256 do conversor, do
executável Leanify e do ambiente Lean no plano. Em `loop-primer`, esse modo
prepara a configuração AMKL baseline automaticamente e usa a fonte `.tex`
canônica da candidata. O fluxo manual continua disponível para tentativas
com alvos AMKL, formalizações atestadas e cooperação formal.

O adaptador usa o compilador Leanify do ALBERT em uma cópia de um `.tex`
autônomo e preserva seus bytes. A tradução Opus e a inserção automática de
convenções ficam fora da verificação de fidelidade. A gramática que o
Leanify aceita estabelece a leitura formal. O kernel confere a compilação
e as obrigações que as táticas locais fecham no ambiente fixado. Falha de
cobertura, hipótese aberta, resultado refutado, obrigação aberta ou axioma
fora da política bloqueia o gate antes do júri. A geração de `.lean` é
registrada mesmo quando a certificação fica incompleta.

O modo ALBERT usa um gate com escopo da fonte inteira e exige a solicitação
canônica de W22 sobre a fonte registrada da candidata. O plano AMKL fixa
essa reivindicação no ciclo e a inclui na visão de W22, inclusive quando
não há extratos e o pedido é registrado pelo resultado local de revisão.
O esquema de saída dos autores usa propostas sobre o manuscrito no modo
ALBERT, que gera a formalização após o merge. O relatório e os artefatos
ficam em `state/albert/`. A auditoria confere a ligação
com o plano e a candidata e reproduz a certificação no ambiente fixado.
As etapas posteriores do ciclo continuam usando os contratos existentes.

A verificação mantém prazo limitado, um thread por processo Lean e teto
interno de memória. A auditoria da compilação usa o teto interno de 3.072 MiB.
A etapa de semântica e de provas usa 8.192 MiB no contador interno do Lean
por causa da carga das bibliotecas. O adaptador soma as parcelas de memória
residente proporcional anônima e compartilhada (`Pss_Anon` e `Pss_Shmem`)
do processo e seus filhos. Ele encerra o grupo quando uma amostra alcança
3 GiB. Os mapeamentos de arquivos da Mathlib ficam no cache recuperável do
Linux e têm contagem própria.
Os subprocessos do ALBERT têm core dumps desativados. O gate registra o
estouro de prazo ou memória com diagnósticos padronizados. A compilação
local das dependências pode rodar em um grupo com limites de RAM e swap.

## ADR-102 — Continuidade da síntese após falta de parecer técnico

A consolidação imutável de S20 pode anteceder a geração de propostas
técnicas. Um DepartmentPacket bloqueado exclusivamente pela ausência de
aprovação de propostas pode registrar `unapproved_technical_proposal_ids`.
O campo é restrito a pacotes bloqueados e vincula a disposição a propostas
congeladas. Os IDs ficam retidos de forma definitiva para esse ciclo.

M7 confere a lista com os recibos dos workers e os pareceres do pacote,
vinculados ao pacote de S20. A síntese determina a rejeição das propostas
sem aprovação e de suas dependentes transitivas. Propostas independentes
seguem pelas validações normais. Pacotes bloqueados anteriores, sem esse
campo, e divergências de identidade ou integridade continuam impedindo a
síntese. A revisão de escopo AMKL, os gates matemáticos e os limites de
inferência conservam sua autoridade.

## ADR-103 — Parecer S20 antes do fechamento coletivo

Nos ciclos dos runners routed, a admissão inicia uma fase de workers
registrada no journal. Nenhum pacote final de departamento pode ser
publicado até que todos os W ativos tenham recibo válido ou falha
individual registrada. FREEZE dispensa o papel, não a publicação do
respectivo pacote no fechamento coletivo. Recibos pendentes e reserva
incerta continuam bloqueando o progresso correspondente.

S30, S10, S40, S50 e W23 podem produzir sem depender de pacote S20.
W21 e W22 recebem os pedidos técnicos a partir dos recibos congelados.
Os pedidos usam chaves distintas das de extratos AMKL, vinculam proposta,
base e operação e reservam até 8 KiB no lote para os dados editáveis
exatos oferecidos aos revisores. Requisições fora desse limite continuam
registradas sem aprovação. A dupla concordância positiva comprova a disposição
de S20 para aquele ID. Abstenção, discordância, material inelegível ou
ausência de parecer não aprovam operação. O parecer imutável fica
disponível antes de publicar os DepartmentPackets, sem chamada fora
do plano e sem reabrir pacote. A publicação AMKL continua auditando
seus próprios pareceres de escopo e recibos.

Um departamento pode encaminhar propostas admitidas mesmo quando uma
irmã ficou sem aprovação, conforme o ADR-102. O pacote da fase coletiva
tem status `complete` e registra os IDs recusados no campo
`unapproved_technical_proposal_ids`, substituindo o formato descrito no
ADR-102 para essa fase. No M7, operações sem
parecer e suas dependentes ficam fora da aplicação. A autoridade final
de escrita e os gates científicos continuam nos módulos canônicos.

## ADR-104 — Inferência dimensionada pelo contexto

Novas tentativas do terminal usam um perfil sem cotas de tokens, gasto
ou número de chamadas. A contabilidade permanece no ledger. O contexto
declarado para cada modelo determina quanto cabe na chamada, incluindo
o espaço ocupado pelo prompt e pelo schema. Na entrega dos pareceres
ao meta-revisor, a janela desse destinatário também limita a saída.
O lote de edição de S20 usa o contexto declarado de W21/W22 em lugar
da cota fixa do ADR-103. O gateway pode aplicar suas restrições upstream.

Um worker com resposta recusada e consumo conciliado fica sem
contribuição nesse ciclo. Os demais continuam e o worker pode ser
ativado no ciclo seguinte. Não há nova inferência para corrigir a mesma
proposta. Reservas incertas continuam bloqueando novo despacho.
Os gates científicos e o isolamento de processos locais continuam em
vigor. Configurações históricas preservam a leitura e a auditoria.

## ADR-105 — Dependências entre propostas e encaminhamento a S20

No despacho por inferência, o LOOP omite `dependencies` do schema enviado
a todos os workers e preenche a lista vazia na proposta canônica. O
worker usa `risk.technical_effect_possible` para sinalizar a necessidade
de revisão técnica. S20 recebe o pedido pelo protocolo de parecer e as
aprovações continuam vinculadas à proposta e à operação. O schema
canônico conserva o campo para propostas com IDs de dependência
explícitos. A composição de provas mantém seu contrato próprio.

M7 valida a identidade dos pacotes e recibos antes de resolver as
dependências. Uma referência ausente, um ciclo ou a dependência de
proposta descartada exclui a proposta da ordem de aplicação. Seus
recibos e hashes permanecem na síntese junto com o motivo da exclusão.
As demais propostas seguem pelas validações normais. Divergências de
identidade ou integridade continuam bloqueando a síntese.

## ADR-106 — Devolução de insumos antes do júri

Em novas tentativas do runner, a proposta routed pode devolver a tarefa
recebida com motivo, evidência e um pedido pontual de esclarecimento. Esse
resultado gera um recibo de inferência e um pedido local vinculado ao recibo.
O departamento fica com o worker pendente enquanto espera o retorno pelo
terminal ou pelo comando local. O retorno esclarece a tarefa no contexto
autorizado. A identidade, os arquivos e o escopo do plano permanecem fixos.

Os pareceres de escopo e os pedidos técnicos explícitos de W21/W22 que
recebem veredito `reject` são devolvidos ao worker autor pelo mesmo protocolo
de inferência antes da entrega final do parecer. A réplica esclarece a
proposta recebida e passa pela validação normal. O autor da réplica não
ganha permissão para substituir a proposta congelada. Se for necessária
uma proposta diferente, a rejeição da proposta atual continua válida.
O revisor recebe a réplica no contexto da tarefa e reavalia a evidência
original. A negativa mantém seu efeito se o esclarecimento for insuficiente.

Cada chamada adicional tem identidade própria e exige as reservas
anteriores conciliadas. O estado registra o motivo da devolução, o
destinatário e o vínculo com o retorno. Formato inválido, erro operacional
e consumo incerto mantêm o tratamento da rota e do ledger. Gates locais,
júri, meta-revisão, diagnóstico e finalização mantêm seus contratos.

## ADR-107 — Agente de manutenção após parada

O runner pode autorizar no plano até um diagnóstico operacional separado
por tentativa. O agente usa `chatgpt/gpt-6.1-terra` no OmniRoute isolado
e recebe os marcos estruturados dos cinco minutos anteriores à parada.
O monitor é iniciado com o ciclo e grava um snapshot da janela no
incidente. A projeção contém metadados operacionais e evidência
reproduzível de autoria. A fonte, as respostas brutas, o material cego e
as credenciais ficam fora dessa projeção.

Uma parada inesperada em etapa determinística ou um bloqueio durante ou
depois do júri ativa a manutenção. Término normal e ordens do operador
conservam o fluxo existente. O STOP, prazos e reservas abertas ou incertas
impedem novo despacho. O registro local é publicado antes de enviar e
conserva o resultado e uso reportado sem repetir a chamada.

O agente escolhe entre devolver, descartar a contribuição apontada ou
registrar diagnóstico inconclusivo. Um vínculo determinístico entre
artefato, proposta e autor é condição para atribuir a interrupção ao
worker. A devolução constitui um recado com motivo para uma nova
tentativa autorizada com a mesma fonte. O descarte refere-se à
contribuição que causou a interrupção. O agente não altera código,
júri, gates ou estado científico congelado e não reinicia a tentativa.

## ADR-108 — Fonte LaTeX e cópias vinculadas

Novas tentativas operacionais recebem um único `paper.tex` UTF-8. A extensão
do arquivo selecionado no terminal é `.tex`. O plano e os eventos M3 vinculam
três destinos com nomes, tamanhos e SHA-256 próprios: `original` é o backup
congelado, `context` é a cópia somente para leitura e `editable` é a fonte
inicial sob `latex-source/paper.tex` do champion `v0000`. Os hashes iniciais
coincidem porque as cópias começam com os mesmos bytes. O merge cria outra
árvore para aplicar as operações e vincula o TeX resultante pelo inventário
da candidata. Promoção, Pareto e rejeição conservam os destinos existentes.

M3 extrai linhas e identifica elementos diretamente no LaTeX. Os workers
recebem a cópia de contexto, com seu hash verificado antes de materializar
o prompt. A compilação e verificação visual continuam locais. Qualquer PDF
de verificação é um derivado, fora da identidade da fonte. O ALBERT continua
verificando a cópia exata da candidata. Evidências históricas em PDF
continuam verificáveis pelo contrato antigo.

## ADR-109 — Substituição de trechos na fonte editorial

O contrato editorial dos workers aceita `replace_text` com caminho de
arquivo editável, `match` literal da base e `value` substituto. A triagem
e a aplicação em staging exigem uma ocorrência única, inclusive quando
ocorrências se sobrepõem. O conflito existente por arquivo continua a valer.
Somente o merge canônico aplica a operação. A revisão técnica recebe a
operação e o conteúdo anterior pelos mesmos vínculos de proveniência.

`replace` substitui o arquivo inteiro. A admissão de respostas de modelo
sob o novo schema rejeita `replace` do TeX principal quando o valor não
contém um documento completo. A checagem estrutural não substitui os gates
de compilação, correção matemática e renderização. Schemas congelados e
operações históricas conservam a interpretação anterior.

Os prompts por papel e o contrato gerado seguem o schema da fase. O runner
continua responsável pelos campos de protocolo que o schema do modelo omite.

A distribuição dos prompts por papel usa os arquivos fornecidos em sua
íntegra. A compatibilidade de operações continua no contrato gerado e
nos validadores. O M6 usa a janela declarada pelo operador e rejeita
admissão quando o pedido completo excede essa janela.

## ADR-110 — Mensagens de API com contexto por tarefa

As chamadas OmniRoute enviam o papel integral no sistema e usam o schema
de transporte como a referência estrutural da resposta. O briefing
conserva instruções semânticas de provas, revisões e edição. A descrição
estática do schema fica fora da mensagem de tarefa nesse perfil.

Na entrada LaTeX, W41 recebe apenas um trecho da cópia de contexto
autorizada. O materializador verifica o arquivo congelado, seleciona um
trecho de cerca de 3.200 bytes alternado pelo ciclo, preserva as linhas físicas
e vincula o trecho ao hash do contexto da chamada. A instrução limita W41
a um `replace_text` no trecho ou `no_op` quando não houver correção.
Os outros papéis conservam suas entradas e os pareceres continuam
vinculados à evidência canônica. Nenhuma chamada extra busca contexto.

## ADR-111 — Ciclo rejeitado e retorno ao champion

Uma tentativa terminal com ALBERT pode encerrar um ciclo em
`CYCLE_REJECTED` após um relatório M7 válido de falha recuperável. O evento
vincula a candidata e o hash do relatório, mantém o champion publicado e
não cria avaliação, decisão ou promoção. O próximo ciclo tem outro
identificador, recebe os IDs dos gates e inclui na ativação os papéis
responsáveis por corrigir essas falhas. O teto do
plano continua limitando os ciclos iniciados, inclusive os rejeitados.
STOP, reservas não conciliadas, falhas de integridade ou infraestrutura
não autorizam nova chamada. Tentativas já encerradas ficam congeladas.

O pdflatex pode fazer uma segunda passagem no mesmo diretório temporário
quando a primeira pede resolução de referências, dentro do prazo do
gate. O ALBERT preserva relatórios com cobertura insuficiente e registra
uma leitura incompleta sem promover ou certificar o manuscrito.

O payload OmniRoute mantém um lembrete dos nomes obrigatórios e dos
campos mínimos de `no_op`. A estrutura completa continua no
`response_format`. Os locators permanecem limitados à tarefa. O log de
validação registra a regra e, quando conhecida, o nome do campo do schema.
A resposta rejeitada não é exposta nesse log.

## ADR-112 — Normalização de operações vazias e reparo do W31

O schema de transporte admite `{"kind":"operations","operations":[]}`
como representação de ausência de edição. A admissão converte exatamente
esse objeto em `no_op` antes da validação canônica. O receipt preserva o
hash da resposta recebida. A proposta publicada conserva o schema
canônico, no qual um lote de operações precisa ser não vazio.

Para a execução com ALBERT, uma edição de W31 ou W41 no manuscrito usa
`replace_text` com trecho literal da base. W31 recebe instruções da
gramática Leanify e, após leitura incompleta, um resumo limitado e
vinculado ao recibo de leitura da candidata anterior. Um `no_op` registra
ausência de correção. Uma proposta de correção só produz evidência
matemática depois de o ALBERT certificar a candidata canônica. Os prompts
imutáveis continuam sendo os arquivos fornecidos pelo operador.

O briefing próprio de W31 no modo ALBERT autoriza o reparo do manuscrito
mesmo quando não existe alvo AMKL registrado e informa o uso de IDs de
gate em `requested_validations`.

## ADR-113 — Escrita verificável de W31 no perfil ALBERT

W31 trabalha sobre a cópia somente leitura do TeX do champion da tarefa,
com identidade conferida antes do despacho. O contrato gerado exige
inglês controlado em cada enunciado e passo de prova editado. A edição
preserva hipóteses, quantificadores, conclusões, argumento, rótulos
e referências. Mudanças na sintaxe LaTeX necessárias à leitura devem
fazer parte da mesma operação localizada.

Um teste de gramática isolado verifica a leitura e certificação pelo
ALBERT e Lean antes do teste real. Na execução, a revisão técnica
continua avaliando a equivalência matemática e a compatibilidade
LaTeX. O gate do ALBERT continua avaliando a candidata integral.

## ADR-114 — Operações `replace_text` disjuntas, testemunhos ALBERT e diagnóstico estruturado

Uma mesma proposta pode conter múltiplas operações `replace_text`
direcionadas ao mesmo arquivo editável quando todas as operações sobre
esse arquivo na proposta forem `replace_text`, cada `match` ocorrer
exatamente uma vez no arquivo-base e os intervalos correspondentes forem
estritamente disjuntos (sem sobreposição). A triagem e a aplicação em
`synthesis.py` aplicam as substituições simultaneamente por deslocamento
decrescente e validam a integridade estrutural do documento resultante
para `latex-source/paper.tex`. Operações mutantes de propostas distintas
sobre o mesmo arquivo, ou mistura de `replace_text` com `replace`/`remove`/`add`
no mesmo arquivo, continuam rejeitadas como sobreposição.

No adaptador local do ALBERT (`albert.py`), `_fill_standard_tactics` amplia
a busca determinística de testemunhos `leanify_values` para metas
`satisfiableK` de uma, duas ou três variáveis, preservando a verificação
integral pelo kernel Lean e a lista fechada de axiomas padrão. O feedback
`reading_feedback` projeta categorias estruturadas e limitadas dos achados
do Leanify (sem copiar prosa bruta da candidata) e reporta também
`open_or_rejected_proof`.

No despacho roteado (`execution.py`), o briefing de W31 no perfil ALBERT
orienta o uso de operações `replace_text` disjuntas para declarar
ambientes/vocabulário no preâmbulo e reescrever todos os resultados e
provas não lidos na gramática Leanify. No perfil Luna, todos os workers
recebem lembrete objetivo de que `requested_validations` aceita apenas
lista vazia ou IDs curtos de gate.

## ADR-115 — Resposta compacta de W31 e prévia LaTeX para S20

No perfil Luna com ALBERT, W31 recebe uma instrução de geração de até
6.000 tokens para entregar alterações completas e independentes. O
manuscrito integral continua disponível. W31 corrige primeiro um resultado
com a prova correspondente e pode incluir outros blocos completos no mesmo
lote. Ele deve usar o ambiente `proof` fornecido por `amsthm` e só editar o
preâmbulo quando a mesma proposta corrige um bloco que precisa daquela
mudança. O schema de transporte de W31 admite o lote disjunto do ADR-114,
com o limite canônico de operações. W41 continua limitado a uma edição.
A instrução de geração não é um teto imposto pelo gateway.

A visão técnica de S20 identifica o compilador local e o estilo Leanify
congelado no champion. Para operações localizadas de W31 sobre o TeX
principal no modo ALBERT, o LOOP registra a compilação de uma cópia
temporária com as substituições exatas, usando o mesmo comando limitado
do gate LaTeX. O registro vincula a revisão ao hash da fonte proposta,
indica se o corpo mudou e inclui o código de saída, sem texto bruto da
compilação. A prévia é congelada junto da solicitação técnica. Os dois
pareceres continuam obrigatórios para aprovar a proposta, e o ALBERT
certifica a candidata integral depois do merge.

Na revisão de uma conversão para Leanify, preservar um argumento válido
é objetivo expresso. W21 e W22 verificam a equivalência e a efetividade
da adaptação, sem exigir mudança matemática. A admissão de propostas
ALBERT remove `correctness_math` de pedidos feitos por outros papéis. O
pedido formal e seu vínculo canônico com a fonte continuam sendo do W22.

Um timeout pós-admissão sem recibo mantém a chamada `UNCERTAIN`. A
tentativa afetada permanece congelada. A nova configuração só é usada
em nova tentativa explicitamente autorizada.

## ADR-116 — Tradução de LaTeX antes da ingestão

Novas tentativas Luna `context-only` com ALBERT e manuscrito LaTeX
autônomo incluem uma etapa de tradução em inglês antes do M3. O plano
congela o contrato, o modelo `chatgpt/gpt-6-luna`, a rota OmniRoute e o
limite de uma chamada. Somente o início autorizado no namespace isolado
permite o despacho. Uma interrupção após o despacho congela a tentativa.

O tradutor recebe a prosa com marcadores que representam regiões
protegidas de TeX, incluindo os blocos matemáticos, comandos, chaves de
referências e delimitadores. O runner reconstitui o documento usando os
bytes protegidos do original, exige o mesmo conjunto e ordem de marcadores
e rejeita sintaxe LaTeX nova na prosa. Os nomes impressos dos ambientes
de resultado e os títulos são prosa traduzível. A política preserva os
identificadores dos ambientes e as relações entre contadores.

O M3 mantém o original e o identificador da tentativa vinculados ao
arquivo entregue. As cópias de contexto e de edição do champion inicial
usam o derivado inglês e a identidade do M3 vincula o recibo da tradução.
O ALBERT recebe a candidata canônica para leitura e certificação pelo
Leanify e pelo kernel. Ele não executa tradução por IA. W31 mantém a
responsabilidade por correções formais localizadas no manuscrito em
inglês. O gate do artigo integral continua obrigatório.

## ADR-117 — Diagnóstico técnico sanitizado do ALBERT e cola de gramática Leanify para W31

Na execução real de dez ciclos com o ADR-116 (`attempt-74ec66ca-cf6c-4026-b179-07ecc6181a66`),
a tradução integral preservou fórmulas e marcadores protegidos, mas o
Leanify rejeitou todas as candidatas por `incomplete_reading` (`0/5`
provas completas). A inspeção mostrou três lacunas operacionais no canal
entre o ALBERT e o W31: o ciclo 1 partia sem diagnóstico da tradução
inicial; `reading_feedback` projetava apenas linha e categoria genérica
sem indicar ambiente (`definition`, `example`, `proof`, `text`), linhas
das provas incompletas nem o token técnico rejeitado (notação, símbolo ou
substantivo); e o briefing de W31 trazia instruções mínimas de gramática
e orientava reparar apenas um bloco por vez mesmo sob gate integral.

O módulo `albert.py` passa a:
1. Projetar feedback estruturado e sanitizado (`_format_reading_feedback`,
   usado por `reading_feedback` e por `baseline_reading_feedback`),
   incluindo cobertura por ambiente (explicitando `example` e falhas em
   `text`), intervalos de linhas das provas incompletas e até 20 achados
   com token técnico estritamente filtrado por allowlist (notação LaTeX
   simples, identificador de símbolo, substantivo alfanumérico curto ou
   regra fixa de contradição), mantendo a proibição estrita de copiar
   prosa bruta do manuscrito ou da candidata.
2. Fornecer `baseline_reading_feedback(root)` usando apenas a leitura
   determinística (`convert(..., certify=False)`, sem acionar o kernel
   Lean) sobre o `latex-source/paper.tex` do champion inicial, para
   alimentar `controller.albert_reading_feedback` antes do ciclo 1 em
   `scripts/local_loopback_full_cycle.py`.
3. Publicar `LEANIFY_GRAMMAR_GUIDE` e `LEANIFY_GRAMMAR_GUIDE_SHA256`,
   uma cola compacta baseada em `leanify/docs/writing.md` com formas
   aceitas de binders, definições locais, hipóteses, contradição, casos,
   passos de prova e restrições de notação.

O briefing de W31 em `execution.py` passa a incluir
`LEANIFY_GRAMMAR_GUIDE` e remove a orientação conflitante de editar
apenas um bloco isolado quando há múltiplos blocos não lidos ou com
falha reportados no diagnóstico. O gate integral do ALBERT, o contrato
de tradução do ADR-116, os prompts imutáveis (`prompts/immutable/*.md`),
a revisão S20 e a verificação pelo kernel Lean permanecem inalterados.

## ADR-118 — Geração dos workers sem teto específico por papel

O perfil Luna direto usa a janela disponível do modelo para todos os
workers no modo `context-only`, descontando as mensagens e o schema.
Remove-se a restrição de 6.000 tokens do W31. No perfil Luna direto com
orçamento, removem-se as cotas de saída por worker. Continuam valendo o
teto comum do perfil, o orçamento congelado e a capacidade do modelo.
Os envelopes do perfil direto com orçamento são redimensionados para que
o preflight ainda consiga reservar o mesmo número de chamadas quando
todos os workers usam o teto comum, inclusive quando compartilham modelo.

O feedback do ADR-117 só inclui substantivos presentes em uma lista
explícita de termos técnicos. O diagnóstico inicial usa apenas Leanify
check. Se a leitura diagnóstica atingir limite de tempo ou memória, o
ciclo pode começar com a instrução padrão e a indicação do impedimento.
Os gates canônicos continuam decidindo a aprovação da candidata.

## ADR-119 — Espera por modelo e deduplicação da revisão técnica

O runner local serializa as chamadas de cada modelo entre tentativas do
mesmo checkout. A espera acontece antes da admissão de inferência e
não reserva tokens nem cria uma chamada. STOP e prazo são reavaliados
durante a espera. Modelos diferentes usam locks independentes. O
tradutor e a manutenção usam o mesmo mecanismo. Timeouts mantêm os
recibos e os bloqueios existentes da tentativa.

O tamanho de cada chamada continua sujeito à janela do modelo. Para W21
e W22, quando o TeX de contexto é byte a byte o mesmo original que a visão
técnica já contém em `before`, o materializador envia seus bytes uma vez.
Mantém as operações, os locators, a prévia LaTeX e os pareceres obrigatórios.
O diagnóstico da admissão grava a fase, a estimativa e a janela quando
a compilação das mensagens excede o contexto.

## ADR-120 — Contexto técnico compacto e sem perda de evidência

O prompt Luna dos revisores W21 e W22 materializa os documentos canônicos
de revisão como objetos JSON, mantendo seus locators e hashes. Quando
mais de um pedido técnico repete exatamente o mesmo arquivo-base, a
projeção inclui seus bytes uma vez e usa referências nos demais pedidos.
As operações mantêm o texto anterior e o substituto para comparação e
ganham linhas de origem calculadas sobre a base. Histórico sem recibos
e locators de blackboard sem registro associado são omitidos da projeção.

As instruções dos papéis, o briefing, a rubrica, as regras de verificação
e os enunciados autorizados são preservados. O texto íntegro da base
continua disponível na revisão, incluindo definições e hipóteses fora
dos trechos editados. A projeção muda a serialização e a redundância
do prompt, sem alterar a visão canônica, os pareceres ou os gates.

## ADR-121 — Devolver leitura incompleta ao tradutor Luna

O ALBERT/Leanify é o leitor local do TeX e o kernel Lean é o certificador.
O leitor localiza as sentenças que não conseguiu interpretar, informa
ambiente, linhas e categoria da falha e disponibiliza o diagnóstico sem
copiar mensagens livres do parser. Uma leitura incompleta pede uma revisão
de redação. Uma obrigação Lean aberta requer trabalho de prova.
Durante a certificação, o runner registra a leitura incompleta antes de
inicializar o projeto Lean gerado.

No perfil ALBERT com tradutor Luna, o plano congela o contrato de uma
chamada corretiva para a leitura inicial e até uma por candidata com
`incomplete_reading`. A mesma fila por modelo, a rota isolada e o prazo da
tentativa regem essas chamadas. O tradutor recebe o TeX inglês com
marcadores de proteção, as linhas afetadas e instruções explícitas de
gramática controlada. Deve preservar fórmulas, estrutura, significado e
todos os passos. O runner registra o diagnóstico, despacho e recibo por
origem. Resposta consumida que altera regiões protegidas é descartada com
recibo. Despacho ambíguo mantém o bloqueio de segurança.

A correção produz uma cópia consultiva e W31 recebe uma prévia localizada
para aplicar as mudanças cabíveis ao champion via proposta e revisão
normais. O runner fecha uma candidata incompleta sem júri ou promoção e
continua ao próximo ciclo autorizado com o champion preservado. A
contabilidade canônica `CYCLE_REJECTED` segue registrando que aquela
candidata ficou sem certificação. STOP, limites de execução, integridade
e verificação matemática continuam regidos pelos contratos canônicos.

## ADR-122 — Loop de revisão direto no TeX

Novas tentativas configuradas com um manuscrito TeX e sem perfil formal
explícito usam os bytes de entrada como base e contexto. O loop deixa de
acionar ALBERT, Leanify, Lean e o tradutor Luna. Os workers trabalham no
idioma do manuscrito. O terminal usa essa modalidade por padrão.

O plano congela a configuração M7 de revisão. O gate `correctness_math`
mantém o campo de protocolo e verifica a revisão S20 das propostas
técnicas efetivamente aceitas para merge. Sua aprovação indica que a
candidata está apta à avaliação matemática pelo júri, sem atestação
formal. Os gates de integridade, dependências, falhas críticas, LaTeX,
PDF e o rito de decisão continuam aplicáveis. Revisão técnica, júri,
fila por modelo e devoluções continuam executados pelo fluxo canônico.

Os perfis científicos AMKL fornecidos explicitamente conservam seus
contratos e artefatos. Tentativas históricas com ALBERT ou tradução
permanecem disponíveis para inspeção e auditoria. Os novos despachos
requerem um plano novo.

## ADR-123 — Janela mínima para platô global

Novos diagnósticos exigem uma sequência de ao menos 50 ciclos avaliados
para classificar `GLOBAL_PLATEAU`. O ganho absoluto fica abaixo do MDE em
toda essa janela, ou em uma janela maior se o plano informar esse valor.
Um ciclo rejeitado quebra a sequência de avaliações. A rodada extra do júri
faz parte do mesmo ciclo.

Quando o resultado recente satisfaz os critérios de platô global mas ainda
falta histórico contínuo de estagnação, M9 registra `OBSERVING`. M10 usa a
avaliação canônica e suas regras comuns de decisão nesse estado. O platô
local, falhas técnicas, regressão e inconclusão do júri seguem as regras
existentes. Os diagnósticos novos usam a versão 1.2.0. A auditoria dos
diagnósticos históricos 1.1.0 reaplica a regra de sua versão.

## ADR-124 — Continuidade multiciclo, isolamento AppArmor e entrada PDF+ZIP

O isolamento de rede do gateway (`scripts/amkl_gateway_isolation.py`) usa
`unshare --user --map-current-user --keep-caps --net` quando permitido pelo
kernel e recorre ao perfil de sistema do `bwrap` (`--dev-bind / /
--unshare-user --unshare-net --uid <uid> --gid <gid> --cap-drop ALL`) em hosts
Linux com `kernel.apparmor_restrict_unprivileged_userns=1`. Em ambos os casos
todas as verificações fail-closed de `gateway_network_isolated()` permanecem
inalteradas (`uid_map` único, `ns/net` pertencente ao `ns/user`, `NoNewPrivs=1`,
capabilities zeradas, somente interface `lo`, tabela de rotas vazia e somente
`127.0.0.1:20128` em escuta).

Na revisão direta (`manuscript_review`) e nos ciclos posteriores a uma promoção
(`champion != v0000`), todos os workers recebem como contexto somente leitura o
`latex-source/paper.tex` do champion vigente em vez da cópia inicial `context.tex`
de `v0000`, e a revisão direta passa a fornecer a projeção limitada e
hash-bound `task_history()` por worker (últimos 8 receipts do próprio papel em
`state/formal/<run_id>/cycles/cNNNN/history-<role>.json`) em vez do
`snapshot.json` completo da orquestração, evitando estouro de contexto
(`context_overflow_before_dispatch`) a partir do ciclo 2 em execuções
multiciclo. O materializador de contexto deduplica também o `paper.tex` do
champion vigente quando idêntico ao `before` da visão técnica de `W21`/`W22`. O
impacto da revisão direta usa severidade suficiente para manter os workers
produtores em modo `RUN` nos ciclos subsequentes, preservando `W22` e `W53` em
`CHECK`. O briefing de operações explicita que `evidence/annotations/` é
reservado exclusivamente ao operador `annotate`, e o briefing de responsabilidade
em `manuscript_review` (`scientific_brief.py`) explicita que não existe registro
separado de claims substantivos além do claim de proveniência da ingestão: o
próprio `latex-source/paper.tex` é a entrada autorizada completa e o worker não
deve emitir `input_return` apenas pela ausência de claims pré-extraídos no
blackboard.

Em `inference.py`, no modo `manuscript_review`, `agent_proposal_model_schema()`
passa a restringir `affected_claims.items` ao `enum` dos `claim_id`s registrados
no blackboard e vigentes no ciclo ativo (`last_validated_cycle >= cycle_id`)
para todos os workers (impedindo texto livre ou claims obsoletos em
`affected_claims` que derrubavam o gate `claim_dependencies`) e estende o
contrato de edição localizada (`replace_text` em `latex-source/paper.tex` ou
`no_op`, sem `unified_diff` nem `op: replace` com `value: null`) aos produtores
`W11` e `W51` além de `W31` e `W41`. Em `scripts/local_loopback_full_cycle.py`,
ao entrar em `cycle > 0` em `manuscript_review`, o claim de proveniência no
blackboard é atualizado com `last_validated_cycle = cycle` e, após `PROMOTE`,
revinculado ao `source_hash` do champion vigente com `supersedes`, alinhando o
comportamento ao fluxo multiciclo do AMKL. Em `gates.py`, `math_critical_issues`
verifica a presença de `context["affected"]` antes de consultar issues críticos,
retornando falha estruturada em vez de exceção `KeyError` caso
`claim_dependencies` tenha falhado.

No modo `--context-only`, o teto global de julgamentos extras no ledger passa a
`None` (enquanto `decision-policy.yaml` continua limitando a 1 julgamento extra
por ciclo); em execuções multiciclo com cota fixa, `max_extra_judgments`
acompanha o número de ciclos planejados. Durante a revalidação histórica de
ciclos anteriores em `delivery.py`, `pareto_relation()` desconsidera referências
Pareto publicadas em ciclos iguais ou posteriores da mesma execução, evitando
contaminação retroativa da auditoria multiciclo sem relaxar a comparação da
fronteira no ciclo ativo.

`scripts/local_loopback_full_cycle.py prepare` passa a aceitar também entradas
`artigo.pdf` (+ `source.zip` opcional) via `--pdf-input` ou detecção quando
`paper.tex` não existe no diretório de entrada, inclusive em revisão direta,
preservando o PDF original imutável via M3 (`ingest_legacy_pdf`) e mantendo a
rejeição de diretórios mistos em `latex_source.py`. Em `evaluation.py`, quando o
candidato contém fontes editáveis em `latex-source/*.tex`, `extract_content()`
omite os artefatos imutáveis de extração do PDF original em `source/`
(`source/reconstructed.tex`, `source/text.txt`, `source/text-page-*.txt`),
impedindo que cópias estáticas de `v0000` contaminem o pacote cego ou estourem o
limite de contexto do júri em entradas `PDF + ZIP` multipágina.

`inspect_luna_catalog()` passa a conectar diretamente no loopback IPv4
`127.0.0.1` com cabeçalho `Host: localhost:20128` (como já faz
`_signed_gateway_response()`) e limite de leitura de 4 MiB, evitando timeout de
resolução DNS de `localhost` dentro do namespace de rede isolado e comportando
o catálogo completo do OmniRoute.

## ADR-125 — Liberdade de modelos explícitos no OmniRoute 20128 e variantes de esforço

A rota direta do OmniRoute (`http://localhost:20128/v1/chat/completions`) deixa
de ficar restrita apenas ao prefixo `chatgpt/` e ao par `gpt-6-luna` /
`gpt-5.6-luna`, passando a aceitar qualquer identificador explícito
`<provider>/<model>` presente no catálogo local do OmniRoute (por exemplo,
`chatgpt/gpt-6.1-terra`, `chatgpt/gpt-6.1-terra-low`, `codex/...`, `cx/...`,
`openai/...`, `anthropic/...`, `ollama/...`). Aliases dinâmicos (`auto`,
`default`, `latest`) e seleção idêntica entre produção e júri continuam
rejeitados fail-closed.

Em `gateway_evidence.py`, `omniroute_model_parts()` valida a sintaxe
`<provider>/<model>` sem aliases dinâmicos, e `luna_model_group()` preserva a
variante completa normalizada (`<native>` para `chatgpt/`, `<provider>:<native>`
para demais prefixos) em vez de colapsar sufixos de esforço (`-low`, `-medium`,
`-high`, `-xhigh`, `-max`, `-ultra`, `-none`, `-minimal`). Com isso, pares de
variantes distintas como `chatgpt/gpt-6.1-terra` (produção) e
`chatgpt/gpt-6.1-terra-low` (avaliação) recebem `independence_group` distintos,
enquanto o uso do mesmo modelo exato em ambos os lados permanece bloqueado e
perfis históricos (`v2`) continuam compatíveis.

Em `inference.py` (`provider_failure`), para alvos `luna_exploratory`,
`omniroute_served_models()` aceita exatamente o nome nativo sem prefixo ou sua
base sem o sufixo de esforço quando o próprio alvo solicitado declara esse
sufixo (caso observado ao vivo no OmniRoute para `chatgpt/gpt-6.1-terra-low`,
cujo upstream reporta `model: "gpt-6.1-terra"` e `x-omniroute-provider: chatgpt`),
continuando a rejeitar qualquer modelo distinto, prefixo indevido, caixa
divergente ou provedor divergente. Em `inference_providers.py` e
`scripts/local_loopback_full_cycle.py`, `reported_upstream` acompanha o prefixo
`<provider>` de cada modelo selecionado no JSON de papéis.

## ADR-126 — Contexto de revisão em PDF+ZIP e janela declarada em `--context-only`

Em entradas `PDF + ZIP` no modo de revisão direta (`manuscript_review`), o
ADR-124 já omitia `source/*` no pacote cego do júri (`evaluation.py`) quando
`latex-source/*.tex` existia, mas `orchestrator.py` (`_task()`) ainda incluía
`artifacts/extracted/` (`normalized.json`, `reconstructed.tex`, `text.txt` e
páginas) junto de `latex-source/paper.tex` nas tarefas dos workers, multiplicando
em até 6x o volume de contexto enviado a `W11`, `W31` e `W51` em manuscritos
multipágina. Quando `manuscript_review` estiver ativo e
`versions/champion/<champion>/latex-source/paper.tex` existir, `_task()` passa
a entregar aos workers somente `latex-source/paper.tex` (com hash-binding
`readonly:amkl:<sha256>:<path>` para `W31`), mantendo `baseline.pdf` imutável e
auditado pelos gates `source_provenance` e `manifest_integrity`.

Além disso, o perfil-base `docs/examples/amkl-inference-omniroute-luna-direct.yaml`
fixa `context_limit: 82768`, o que bloqueia a apresentação cega A/B do júri sob
o estimador conservador byte-a-token de `compile_request()` em manuscritos
longos (~55 KB por candidata, ~135 KB o par A/B), mesmo quando o modelo
selecionado no OmniRoute 20128 suporta janela muito maior (ex.: 872.000 tokens
em `chatgpt/gpt-6.1-terra-*`). `scripts/local_loopback_full_cycle.py prepare`
passa a aceitar `--context-limit <N>` (`1 <= N <= 2_000_000`) exclusivamente em
execuções `--context-only`. O valor é congelado nos alvos de
`config/budgets.yaml` antes do cálculo de `routing_policy_sha256` e
`plan_sha256`, preservando o default de `82.768` quando omitido e rejeitando o
parâmetro fora de `--context-only`.

## ADR-127 — Centro de Controle CLI: catálogo completo de modelos e esquema animado persistente

O catálogo interativo da CLI (`docs/examples/omniroute-terminal-models.json`)
passa a incluir todas as 62 variantes explícitas de modelos e níveis de esforço
disponíveis no OmniRoute (`gpt-6.3-astra`, `gpt-6.2-astra`, `gpt-6.2-sol`,
`gpt-6.1-terra`, `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol`, `gpt-6-luna`,
`gpt-5.6-luna`, com seus sufixos `-low`, `-medium`, `-high`, `-xhigh`, `-max`,
`-ultra` e `-persistent`). Em `gateway_evidence.py`, `_LUNA_EFFORT` inclui
`persistent` para que `omniroute_served_models()` aceite a identidade nativa
base quando o upstream omitir o sufixo `-persistent`, preservando a separação
de grupos e a rejeição fail-closed de aliases dinâmicos ou substituições
indevidas.

Na seleção de modelos por papel em `scripts/loop_primer_terminal.py`, além da
navegação por setas e entrada manual (`M`), o operador dispõe de um seletor
interativo com busca/filtro (`Espaço` ou `L`) para escolher rapidamente entre
as 62+ opções para qualquer dos 15 workers ou dos 4 papéis de avaliação, com
aplicação em lote (`P` para todos os workers, `A` para toda a avaliação). A
validação de independência entre produção e avaliação e o contrato de plano
congelado (`INICIAR`) permanecem inalterados. A CLI também passa a aceitar
`--context-limit` opcional (repassado ao `prepare --context-only`) e `--watch`
para acoplar a visualização animada a qualquer tentativa existente sem escrever
em sua árvore de evidências.

Para acompanhamento em tempo real após o início do loop, `scripts/loop_primer_visualizer.py`
projeta exclusivamente em modo somente leitura os artefatos duráveis da
tentativa (`DurableStore`, `StructuredLogger`, ativações do blackboard,
recibos de inferência, pacotes departamentais S10..S50, relatórios de gates,
ponteiro de champion e `cycle-progress.json`) em um esquema arquitetural
animado no terminal. O esquema mostra toda a topologia do sistema — Ingestão
M3, Planejamento M00, os cinco departamentos com seus 15 workers (W11..W53),
Síntese, Merge Canônico, Gates Locais, Júri Cego (3 jurados A/B+B/A e
meta-revisor), Diagnóstico M9, Decisão e Finalização M10 — e anima o documento
percorrendo cada etapa e a seta de retorno ao próximo ciclo, mantendo uma
trilha persistente de todos os ciclos concluídos, rejeitados e em andamento.
O visualizador nunca altera o estado da tentativa e tolera rotações atômicas
de logs retendo a última projeção verificada.



## ADR-128 — Catálogo vivo do OmniRoute e substituição automática antes do plano

**Status:** Aceito. **Data:** 2026-12-25. Substitui, no ADR-127, o arquivo de 62
IDs como fonte do seletor.

Em 2026-12-25 o OmniRoute 20128 anunciava 1.862 IDs em `GET /v1/models`, contra
62 no JSON versionado. A lista fixa envelhece a cada modelo ganho ou perdido. A
fonte passa a ser o próprio gateway, lido a cada abertura do `loop-primer`, após
cada recusa de modelo e sob demanda com `list-models`. A leitura é um GET
autenticado em loopback e não envia inferência.

O módulo `omniroute_catalog.py` classifica a resposta:

- **Selecionáveis:** todo ID explícito de geração de texto, de qualquer
  provedor, inclusive nativos com mais de um segmento (`cfp/zai-org/glm-5.2`) e
  variantes `no-think/<provedor>/<modelo>`.
- **Apelidos:** o gateway publica o mesmo modelo sob dois nomes (`cursor/x` e
  `cu/x`, ligados por `parent`), mas `X-OmniRoute-Provider` traz só o prefixo
  curto. Um apelido despachado gastaria a chamada e falharia na conferência de
  identidade. O terminal o converte no nome canônico, e a conferência de
  catálogo o recusa antes da reserva. Isso também impede que um modelo apareça
  como produtor e jurado sob nomes diferentes.
- **Excluídos:** imagem, áudio, vídeo e embedding, e rotas dinâmicas (`auto*`,
  `adaptive`, `kilo-auto`, `openrouter/free` e combos), cujo modelo servido pode
  mudar entre chamadas. A regra do ADR-125 contra aliases dinâmicos permanece.

Se um modelo lembrado ou recusado não estiver disponível, o terminal escolhe o
substituto nesta ordem: mesma família no mesmo provedor, com o esforço mais
próximo; família mais parecida no mesmo provedor; mesma família em outro
provedor. A ordem evita enviar o manuscrito a um novo destino enquanto o
provedor atual atender. A família usada pelo outro lado (produção ou avaliação)
nunca é candidata. Um modelo recusado que continua listado sai da lista com todas
as suas variantes de esforço naquele provedor. Quando o OmniRoute repassa a falta
de login ou de configuração de um provedor (`[401]:`, `[503]: … not configured`),
todos os modelos dele saem da lista, sem pedir outra chave do gateway. Um 503
transitório mantém o tratamento anterior. Sem candidato, o papel fica marcado para escolha manual. A
tela mostra cada troca, e a confirmação lista os modelos congelados.

A substituição só ocorre **antes** do congelamento do plano. Durante a execução
continuam valendo recusa sem fallback, identidade conferida e nova tentativa com
`INICIAR`. O modelo da manutenção (ADR-107) segue a mesma regra: o plano congela
`chatgpt/gpt-6.1-terra` ou o substituto passado em `--maintenance-model`.

Com o gateway inacessível, o JSON versionado serve de lista offline, com aviso.
Constar no catálogo não prova que o provedor aceitará a chamada, a saída
estruturada ou a identidade reportada. Em 2026-12-25, com uma chamada curta
autorizada por provedor, `chatgpt`, `cx` e `kg` responderam com identidade, JSON e
uso válidos. `cxa`, `dva`, `cfp`, `ddgw` e `mmcode` não estavam configurados no
OmniRoute; `cu/gpt-5.6-luna-low` e `ollama/qwen3.5:2b` não existiam no provedor.

## ADR-129 — Escolha de arquivos pela janela do gerenciador de arquivos

**Status:** Aceito. **Data:** 2026-12-25.

Todo ponto do `loop-primer` que pede um arquivo (fonte `.tex`, configuração AMKL e
política matemática) abre a janela de escolha do desktop com `zenity`, que usa o
portal do sistema. No GNOME, a janela é a do próprio Nautilus. Não há dependência
Python nova. Cancelar permite reabrir a janela, digitar o caminho ou sair. Sem
sessão gráfica ou sem `zenity`, a tela volta ao caminho digitado.

A janela só fornece um caminho. A recusa de links simbólicos, a extensão, o limite
de tamanho e a cópia congelada continuam no código do terminal. O processo da
janela não recebe a chave do OmniRoute.

## ADR-130 — Tentativas encerradas no acervo histórico

**Status:** Aceito. **Data:** 2026-12-25. Substitui, no ADR-097, a permanência das
tentativas e dos checkouts diagnósticos em suas raízes de execução.

`runtime/` passa a conter só o que uma run nova usa: o preset do terminal,
`model-dispatch/` e as tentativas novas. As tentativas encerradas, os replays, as
ingestões M3, os smokes M6 e os snapshots de monitoramento ficam em
`arquivo-historico/local/execucoes/`, com os mesmos nomes que tinham em `runtime/`.
Os três checkouts diagnósticos do OmniRoute ficam em
`arquivo-historico/local/gateway-omniroute/`. Nenhuma das tentativas movidas podia
ser retomada: seus planos vinculam versões anteriores da implementação.

A transferência é um rename no mesmo sistema de arquivos, sem reescrever conteúdo,
conferido por SHA-256 (nos checkouts, por contagem e tamanho). Os recibos gravam
caminhos absolutos, então a auditoria M13 recusa uma tentativa lida fora da raiz
original. Para auditar, um bind mount em namespace próprio apresenta o acervo no
caminho antigo só durante o comando, sem mover arquivos nem criar symlinks. O
[runbook](runbook.md#consultar-e-auditar-tentativas-arquivadas) traz o comando.

Relatórios datados, exemplos do P2520 e patches do gateway que nenhum código lê
também passam ao acervo. Contratos, exemplos lidos por código ou testes, o histórico
de sessões e a suíte de testes permanecem (ADR-098).

## ADR-131 — Navegação do terminal: busca, volta e menu ao fim da run

**Status:** Aceito. **Data:** 2026-12-25.

O `loop-primer` passa a ser uma sequência de páginas. Esc volta à página anterior com
o que já foi preenchido e só sai da CLI na primeira. A escolha de cada modelo abre uma
lista com campo de busca, barra de rolagem e mouse, no lugar da troca de um em um com
as setas. O catálogo e as regras de substituição do ADR-128 não mudam.

Ao fim da run, ou diante de um erro na preparação ou na execução, a CLI mostra um menu
em vez de encerrar: trocar os modelos, trocar os documentos, reiniciar a run do zero,
mudar os limites, trocar a chave ou sair. Cada opção abre a página correspondente e
segue direto para a autorização. Se o gateway recusou um modelo ou a chave, a opção que
corrige o problema já vem marcada. A devolução da manutenção (ADR-107) vira uma opção
desse menu, no lugar de digitar `REFAZER`.

Reiniciar do zero relê a fonte e o catálogo, congela outro plano e cria outra tentativa.
Nenhuma opção retoma ou altera a tentativa anterior, inclusive `UNCERTAIN`, e toda
execução continua exigindo `INICIAR`. Trocar documentos ou reiniciar do zero descarta o
vínculo com uma devolução, que vale só para a mesma fonte.

## ADR-132 — Prefixo e nome reportado do mesmo provedor no OmniRoute

**Status:** Aceito. **Data:** 2026-12-25. Altera, no ADR-125 e no ADR-128, a regra de
que `reported_upstream` é igual ao prefixo do modelo.

Em 2026-12-25 a tentativa `attempt-07550994` parou na primeira resposta de
`agy/gemini-helium-medium`. O modelo servido era o pedido, mas o cabeçalho
`X-OmniRoute-Provider` trazia `antigravity` e o plano esperava `agy`, o que gerou
`PROVIDER_IDENTITY_MISMATCH`. O provedor era o correto.

**O que o gateway informa.** No OmniRoute 3.8.55, o cabeçalho é
`getProviderAlias(resolveProviderAlias(prefixo))`. O roteador converte `agy` em
`antigravity` (`open-sse/services/providerAlias.ts`), que não tem alias público
(`src/shared/constants/providers/oauth.ts`). As duas funções instaladas foram
executadas isoladamente, sem gateway nem rede, para os 605 prefixos registrados:

| Prefixo | Cabeçalho | Situação |
|---|---|---|
| `agy` | `antigravity` | divergia; confirmado também na resposta real |
| `fb` | `freebuff` | divergia; confirmado só no código |
| `gld` | `gitlab-duo` | divergia; confirmado só no código |
| `chatgpt`, `cu`, `cx`, `cxa`, `cfp`, `kg`, `dva`, `ddgw`, `mmcode`, `ollama` | igual ao prefixo | sem mudança |

Nomes longos, como `cursor/` e `codex/`, também recebem outro cabeçalho (`cu`, `cx`),
mas o catálogo os liga ao nome curto por `parent`. O ADR-128 já os converte no terminal
e os recusa antes da reserva. Isso depende do modo `dual` do catálogo, que é o padrão;
no modo `canonical` não há `parent`, e esses nomes continuam recusados na resposta.
`opencode/`, `xiaomi/` e `wbai/` são atalhos de digitação do gateway, fora da tabela.

**Decisão.** `omniroute_reported_provider()`, em `gateway_evidence.py`, traduz só
`agy`, `fb` e `gld`. Novos planos congelam em `reported_upstream` o nome que o cabeçalho
traz. A conferência da resposta não mudou: ela compara o cabeçalho com o valor
congelado, então outro provedor continua recusado, e o modelo servido segue a regra
exata do ADR-125. Uma versão nova do OmniRoute pode mudar esses nomes; a tabela precisa
ser conferida de novo, e um nome desconhecido falha fechado.

**Independência entre produção e avaliação.** Aliases do mesmo provedor contam como um
só. O catálogo lista `agy/x` e `antigravity/x` sem `parent` entre eles, e ambos chegam
ao mesmo modelo no mesmo provedor. Antes, eles formavam grupos distintos e o mesmo modelo
podia produzir e avaliar. O grupo agora usa o nome reportado (`antigravity:x`) nos dois
casos, e a seleção é recusada no terminal e na criação do plano. A substituição do
ADR-128 também os trata como um provedor. Modelos diferentes do mesmo provedor e o mesmo
modelo em provedores diferentes (`chatgpt/` e `cx/`) seguem a regra do ADR-125.

**Planos anteriores.** Um plano congelado com `agy` e grupo `agy:x` ainda carrega para
consulta e auditoria, e sua recusa registrada é recalculada com o mesmo resultado.
Misturar o grupo antigo com o nome novo, ou o inverso, é recusado. Nenhuma tentativa
encerrada é retomada, e uma nova run exige um plano novo.

## ADR-133 — Janela de contexto real de cada modelo

**Status:** Aceito. **Data:** 2026-12-25. Substitui, no ADR-126, o padrão de 82.768
tokens em `--context-only` com o JSON de modelos.

**Problema.** O perfil fixava 82.768 tokens para qualquer modelo. Em duas runs de
2026-12-25, um artigo de 55 KB bloqueou W11, W31 e W51 antes do envio (cerca de 89 mil
tokens estimados) e parou a run no júri, que recebe duas versões do texto. O catálogo
informava 1.048.576 ou 872.000 tokens para os modelos escolhidos.

**Decisão.** Ao preparar a tentativa, o runner lê no catálogo a janela de cada modelo
selecionado e a congela em `config/budgets.yaml`, antes dos hashes do plano. Vale o menor
valor entre `context_length` e `max_input_tokens`, até 2.000.000. Um modelo sem esse dado
mantém o valor do perfil. `--context-limit` continua valendo para todos os modelos e,
como `--skip-luna-catalog`, dispensa a leitura. Se o catálogo não responder, o preparo
falha com a causa: um limite menor adotado em silêncio repetiria o bloqueio. A leitura é
um GET em loopback e não envia inferência.

**Estimativa.** A conta parte de um token por byte. Em 1.111 recibos guardados, as chamadas
reais usaram um token a cada 2,9 bytes ou mais. Em `context-only`, quando a primeira conta
não cabe na janela, a chamada é medida a dois bytes por token. Se ainda assim não couber,
ela é barrada antes do envio. O recibo registra a estimativa usada.

**Erro legível.** Quando nem a segunda conta cabe no júri, o resultado traz o modelo, a
janela e o tamanho necessário, e o terminal sugere trocar os modelos. Antes aparecia só
`juror adapter 'juror-math' failed`. Um worker sem espaço continua sendo dispensado no
ciclo, com o alerta `inference_context_blocked`.

Planos já congelados não mudam. As tentativas bloqueadas não são retomadas.

## ADR-134 — Resposta estruturada: rota sem schema no transporte e defeitos de forma

**Status:** Aceito. **Data:** 2026-12-25. Estende os ADRs 069 e 112 e corrige o ADR-133.

**Problema.** Em 2026-12-25 a tentativa `attempt-ca9f3f18` mostrou quatro workers com
`schema_invalid` e parou no júri. Eram duas causas independentes:

- **A parada.** `agy/claude-opus-5-5-medium` respondeu HTTP 400: `tool_choice: type "tool"
  and "any" are not supported for this model`. O Antigravity transforma o JSON Schema em
  chamada obrigatória de ferramenta, que esses modelos Claude não aceitam. Nos registros do
  gateway, toda chamada desses modelos sem schema foi aceita, e a única com schema foi
  recusada.
- **As recusas.** As sete de workers entre 22 e 25 de dezembro eram respostas `no_op`
  completas, com `justification` acima de 500 caracteres. O schema reduzido do transporte
  não leva `maxLength`, e a instrução só informava o mínimo. O modelo era avaliado por um
  limite que não conhecia. Uma recusa dessas descarta o parecer do papel, mas não para a run.
  No mesmo período, um voto do júri foi recusado só pela citação acima de 160 caracteres.

**Decisão.**

1. Para modelos Claude por `agy/` ou `antigravity/`, o pedido segue sem `response_format`.
   O schema completo vai na mensagem de sistema; os pedidos do júri já o traziam. A
   validação da resposta não muda. As demais rotas continuam com o schema no transporte.
2. A instrução dos workers lista os limites que o transporte omite, lidos do próprio schema.
3. Antes da validação, o sistema acerta só defeitos de forma: corta `justification`, a
   citação e a explicação do júri no limite; troca um `unified_diff` vazio por `no_op`;
   e retira de `requested_validations` frases longas demais para ser um ID de gate. Se o
   campo faltar, vale a lista vazia, exceto no W22. Uma frase que cite `correctness_math`
   continua recusada, por ser ambígua.
4. O corte é registrado em `inference_normalized_output` e no campo `normalized` do evento
   do recibo. A resposta original fica intacta em `state/inference/<run>/normalized/`, e o
   recibo mantém o hash dela.
5. O diagnóstico de uma recusa aponta o defeito dentro da operação escolhida, em vez de
   `oneOf:patch_or_operations`. O resultado da run traz o erro original que o júri
   encapsulava, e uma recusa ao schema aparece no terminal como modelo a trocar.

**O que não muda.** Nenhum limite foi ampliado. Edições, vereditos, notas, vencedor,
confiança, claims e pareceres por enunciado nunca são ajustados: um defeito neles recusa a
resposta. Não há repetição de chamada nem reparo por outro modelo.

**Correção do ADR-133.** A estimativa de dois bytes por token era aceita na preparação, mas a
conferência do corpo ainda exigia um byte por token e barrava a chamada antes do envio.
Agora o limite acompanha a estimativa quando o pedido só cabe na janela por ela.

**Evidência.** As 101 respostas de workers recusadas e guardadas foram reprocessadas offline.
Com o contrato da run mais recente, 72 passam. Restam 29, quase todas de formatos antigos que
o transporte atual já impede. Das sete recusas de 22 a 25 de dezembro, seis
passam; a do W22 não pôde ser refeita sem os itens de revisão do ciclo, e seu único defeito
registrado era a justificativa longa. Falta confirmar o Claude pelo Antigravity em uma run real.

Planos congelados e tentativas encerradas não mudam, e nenhuma é retomada.

## ADR-135 — Ciclo mais rápido e com menos tokens

**Status:** Aceito. **Data:** 2026-12-25. Estende os ADRs 119 e 120.

**Problema.** Nas tentativas `attempt-64dc9bdf` e `attempt-28c6f526`, 95% do tempo foi espera
pelas respostas dos modelos, uma chamada de cada vez. Os produtores de um ciclo somavam de
102 a 137 s, embora o mais lento levasse de 40 a 59 s. O trabalho local, cerca de 8 s por
ciclo, vinha quase todo de repetição: revalidar os mesmos schemas, reler os mesmos YAML,
conferir de novo linhas já conferidas e redesenhar as mesmas fontes a cada compilação LaTeX.
Nas mensagens, cada letra acentuada do manuscrito ia como `\uXXXX`, que custa vários tokens.

**Decisão.**

1. **Chamadas simultâneas.** Na revisão de TeX com `--context-only`, os produtores de um ciclo
   são despachados juntos. O mesmo vale para W21 e W22, quando há pedidos técnicos, e para os
   três jurados. Nenhum deles lê a resposta de outro da mesma fase. Só a espera se sobrepõe:
   `lanes.py` deixa uma faixa por vez executar código local, e os resultados são entregues na
   ordem da execução em série. Cada jurado continua fazendo A/B e depois B/A.
2. **Limite congelado.** O plano grava `concurrency` (padrão 4, máximo 8), e o orçamento usa o
   mesmo número. Planos sem o campo, o caminho AMKL e a captura de respostas brutas continuam
   em série. `--concurrency 1` conserva a execução em série em uma tentativa nova.
3. **Fila por modelo.** A espera do ADR-119 passa a ter até `concurrency` vagas por modelo.
   Uma tentativa em série continua usando só a primeira.
4. **Trabalho local.** O processo lembra o resultado de verificações puras pelo conteúdo exato:
   schema, YAML, recibo e linha de journal. Os arquivos continuam sendo lidos do disco a cada
   uso, falhas não são lembradas e qualquer byte diferente refaz a verificação. As fontes que
   o TeX gera ficam em uma pasta do processo. Uma fonte `.tex` que traga ou grave arquivos de
   fonte não compartilha essa pasta.
5. **Texto literal.** Nas rotas de geração pela janela, as mensagens dos workers e dos jurados
   levam o manuscrito em UTF-8. Caracteres invisíveis continuam escapados. O valor JSON é o
   mesmo, e hashes e identidades seguem calculados sobre a forma canônica ASCII.

**O que não muda.** Modelos, esforço, rubrica, prompts, número de chamadas, gates, júri cego,
Pareto, STOP, `fsync` e cadeia de hashes. Não há repetição de chamada.

**Custo aceito.** Quando uma falha encerra a run, as chamadas já enviadas terminam e guardam
seus recibos. Com o padrão, podem ser até três a mais que na execução em série. Um provedor
com limite de chamadas simultâneas pode recusar; nesse caso, use `--concurrency 1`.

**Evidência.** Offline, com backend simulado e um manuscrito real, a versão anterior e a nova
fizeram as mesmas 24 chamadas em dois ciclos e chegaram à mesma decisão. O conteúdo decodificado
das mensagens é igual, exceto pelo hash do manifesto promovido, que já variava entre duas
execuções da versão anterior, e pelo limite de saída, recalculado sobre a entrada menor. O
trabalho local dos dois ciclos caiu de 31,8 s para 8,3 s, e a entrada, de 168,0 mil para
148,6 mil tokens (`o200k_base`). Com 4 s de espera simulada por produtor e 2 s por jurado,
os dois ciclos passaram de 97,8 s para 31,4 s. O ganho de tokens depende do idioma: em inglês
é pequeno. Falta medir em uma run real.

## ADR-136 — Gemini pelo Antigravity recebe todas as opções de edição

**Status:** Aceito. **Data:** 2026-12-25. Estende o ADR-134.

**Problema.** Em runs reais com `--context-only`, os quatro ciclos completos terminaram com todos
os workers em `no_op`, e modelos escreveram que o schema de transporte só permitia `no_op`. Para
os Gemini do Antigravity, isso era verdade. O OmniRoute 3.8.55 converte o `response_format` em
`responseSchema` e, nessa conversão (`cleanJSONSchemaForAntigravity`, `flattenAnyOfOneOf`), troca
cada `anyOf`/`oneOf` por um só ramo. Entre objetos, fica o primeiro. Em `patch_or_operations` o
primeiro é `no_op`; dentro de `operations`, a união que contém `replace_text` tem o mesmo problema.
A validação local continuava aceitando edições que o modelo não podia escrever.

**Decisão.**

1. Para modelos Gemini por `agy/` ou `antigravity/`, quando o schema da resposta tem uma união com
   mais de um ramo não nulo, o schema completo vai na mensagem de sistema, como no ADR-134.
2. Nesse caso o pedido leva `response_format` igual a `{"type": "json_object"}`. O OmniRoute o
   converte só em `responseMimeType: application/json`: a resposta continua restrita a JSON, sem
   um schema que o conversor possa reduzir. Os modelos Claude seguem sem `response_format`.
3. Um schema sem essa união continua no transporte. É o caso do júri, da meta-revisão e dos papéis
   que só podem responder `no_op`. Um campo anulável não conta, pois o conversor o preserva.

**Alternativas descartadas.** Pôr `operations` como primeiro ramo só trocaria a opção perdida: o
modelo ficaria sem `no_op`. Achatar a união em um objeto com campos opcionais exigiria outro
contrato de resposta e uma tradução antes da validação, porque o modelo poderia misturar campos
de ramos diferentes. Enviar sem `response_format`, como no Claude, funcionaria, mas abriria mão
da saída em JSON sem necessidade.

**O que não muda.** A validação da resposta, os limites, as demais rotas, o plano e os recibos. O
custo é o schema passar a contar como texto do prompt. `transport_schema_sha256` continua a
identificar o schema projetado, mesmo quando ele não segue no transporte.

**Limites conhecidos.** O mesmo conversor atende outros modelos do Antigravity (`gpt-oss`) e os
provedores `gemini/` e `vertex/`. Essas rotas não foram alteradas aqui.

**Evidência.** Offline, a função do OmniRoute instalado foi executada sobre os schemas de W11, W21,
W41 e W51, completos e reduzidos: em todos, `patch_or_operations` saiu só com `no_op`. O pacote
compilado do OmniRoute traz o mesmo tratamento de `json_object`. Um teste com gateway simulado
mostra os dois ramos no pedido e uma edição `replace_text` aceita. Falta confirmar em uma run real
que o Gemini passa a propor edições; `no_op` continua sendo uma resposta válida.

Planos congelados e tentativas encerradas não mudam, e nenhuma é retomada.

## ADR-137 — Harness dos contratos, constatações do júri e fusão por trecho

**Status:** Aceito. **Data:** 2026-12-26. Revê a sobreposição entre propostas dos ADRs 067 e 114.

**Problema.** As runs recentes de revisão em TeX quase não promoviam champion. A leitura das
tentativas guardadas mostrou três causas:

- **Fusão por arquivo.** Duas propostas que tocavam o mesmo arquivo eram tratadas como conflito.
  O manuscrito é um só `paper.tex`, então cada ciclo aproveitava uma proposta, escolhida pela
  ordem do ID, que é um hash. Em 16 ciclos, 26 propostas foram descartadas assim. Na
  `attempt-e6e94a22`, a edição do W31, aprovada por W21 e W22, perdeu para um ajuste de
  apresentação do W51. O júri viu só esse ajuste e deu empate.
- **Constatação sem destinatário.** Na `attempt-154a8fed`, o júri reprovou a matemática das duas
  versões ciclo após ciclo pelo mesmo motivo: um teorema do texto-base não supõe limites iniciais
  para χ₀. Nenhum worker recebia a citação, e o defeito impedia qualquer promoção.
- **Contratos sem os fatos que pedem.** O gateway só transporta texto. W51 a W53 respondem por
  compilação, referências e PDF, mas não recebiam aviso do compilador nem dado do PDF.

Nenhum contrato pede pesquisa na internet. O prompt global e os 15 prompts de worker proíbem
ferramentas externas, e o W21 não pode recorrer à literatura para preencher lacunas.

**Decisão.**

1. **Fatos por contrato.** `role_harness.py` declara, para cada worker, os fatos locais que o
   contrato exige além do manuscrito: estrutura, enunciados, equações, figuras e tabelas,
   referências, avisos do compilador e dados do PDF. O LOOP os calcula no champion do ciclo e os
   acrescenta ao prompt, com linha e tamanho limitados. O W41 não recebe nada: seu prompt
   editorial já traz a fonte numerada. Um worker sem entrada impede o carregamento do módulo.
2. **Constatações do júri.** Os papéis de S20 e S30 recebem as citações dos votos que reprovaram a
   matemática do texto-base atual. A ligação é pelo hash do conteúdo, então uma promoção descarta
   o que valia para o texto anterior. Notas e autoria não são repassadas. Se a última candidata
   empatou, W11, W13 e S30 recebem também as citações do empate.
3. **Fusão por trecho.** Operações `replace_text` de propostas diferentes entram juntas quando os
   trechos são disjuntos no arquivo-base. A aplicação é simultânea sobre a base, como já era
   dentro de uma proposta, e a ordem não altera o resultado. Trechos sobrepostos, ou
   `replace_text` misturado com outra operação no mesmo arquivo, continuam em conflito, e a
   proposta perdedora é rejeitada inteira.
4. **Prioridade no conflito.** A vaga fica com o departamento que vem antes em S20, S30, S10, S40
   e S50; o ID só desempata dentro dele. Uma dependência é sempre avaliada antes de quem depende.
5. **Ctrl+C.** O relay de isolamento morria com o sinal e cortava as chamadas em voo, que ficavam
   `UNCERTAIN`. Agora ele ignora o SIGINT enquanto o runner existe, e o runner encerra como já
   previa: espera as respostas enviadas e não inicia outras.

**O que não muda.** O harness não chama modelo nem rede, não edita e não decide. O júri continua
cego, com a mesma entrada. Rubrica, gates, Pareto, STOP, orçamento, aprovação do S20 e regra de
promoção são os mesmos. O caminho AMKL recebe só a fusão por trecho e o relay.

**Custo aceito.** O prompt de um papel cresce até cerca de 4 KB no manuscrito `moa-vap`. A base é
compilada uma vez por champion para o S50. As aprovações do S20 valem para cada proposta isolada;
a união é conferida pelos gates e pelo júri.

**Evidência.** A triagem nova foi reaplicada, só em leitura, aos 16 ciclos guardados com descarte
por sobreposição: das 26 propostas descartadas, 3 ainda conflitam. As 16 uniões foram compiladas em
cópias temporárias; 15 passaram. A outra (`attempt-a4d5a568`) contém uma proposta do W31 que já não
compila sozinha e que reprovou a candidata original no mesmo gate. O corte do Ctrl+C foi
reproduzido no relay anterior, com `unshare` e com `bwrap`, e não ocorre no novo. Que o Ctrl+C tenha
encerrado as tentativas `64dc9bdf`, `28c6f526` e `e6e94a22` é uma inferência dos logs. A suíte passou
com 1115 testes, 14 pulados, sem chamada a modelo.

**Limites conhecidos.** Uma proposta que quebra a compilação ainda derruba a candidata inteira, agora
com mais edições junto dela. As citações do júri são texto de modelo: o worker precisa conferi-las. Um
manuscrito sem erro nem melhoria material continua terminando em empate, e isso é correto. Falta
confirmar em uma run real que candidatas passam a ser promovidas.

Planos congelados e tentativas encerradas não mudam, e nenhuma é retomada.

## ADR-138 — Tarefas dinâmicas (S70) e expansão por assuntos relacionados (S60)

**Contexto.** O plano de um ciclo é fechado antes de qualquer leitura do manuscrito: seis workers
trabalham sempre, e os outros nove só entram depois de uma falha de gate. Nenhum papel transforma o
que encontrou no texto em trabalho para outro. Quando o texto já está bom, os ciclos seguintes
terminam em empate, e a run para por um limite de contagem ou não para.

A pesquisa que apoiou esta decisão está resumida em `docs/architecture.md`. Os resultados usados
aqui: registro durável de pendências com ID estável e edição limitada por âncora (PaperJury,
arXiv 2606.16322); obrigações com objetivo e condição de aceite (Eureka, 2608.19047); parada por
mudança textual pequena em duas transições seguidas (Textual Relaxation, 2607.22653); conferência
determinística de citações contra registros recuperados (CiteTracer, 2605.08583); e separação entre
defeito de cálculo, conferível localmente, e defeito de argumento (SymCode, FaithSieve 2608.26310).

**Decisão.**

1. **Departamentos de extensão.** `S70` (W71 lacunas e objetivos, W72 obrigações de prova e cálculo,
   W73 fechamento de tarefas) e `S60` (W61 cartografia, W62 curadoria, W63 integração) existem só no
   mapa de ativação dos ciclos que os usam. Um mapa sem eles é idêntico ao de antes, e S10 a S50 não
   mudam de composição. Valem na revisão direta de TeX com `--context-only`; o caminho AMKL, a
   topologia de 19 papéis dele e os planos congelados não mudam.
2. **Contrato de tarefa.** `AgentProposal` ganha `task_requests` (papel, trecho literal, objetivo e
   aceite), `task_closures`, `research_queries` e `related_topics`, todos opcionais no schema canônico
   e exigidos só de quem os produz. W71, W72 e os produtores podem pedir tarefas. O LOOP confere papel,
   trecho literal, limites e repetição, dá um ID derivado do conteúdo e congela o registro do ciclo.
3. **Execução das tarefas.** Com tarefas ligadas, os 15 workers ficam ativos. Quem está fora do núcleo
   e não recebeu tarefa entrega um `no_op` local, sem chamada. Quem recebeu lê a ordem de serviço no
   prompt. Uma tarefa fecha como `resolved` só com trecho literal do novo texto indicado pelo W73, como
   `declined` se o destinatário respondeu `no_op`, ou como `exhausted` após duas entregas sem promoção.
4. **Cálculo local.** `arithmetic.py` avalia igualdades numéricas do LaTeX com frações exatas e informa
   `confere`, `não confere` ou nada quando não sabe ler a expressão. É fato para os workers de S20 e
   S30, W63 e W72, não um gate, e não prova completude.
5. **Texto saturado.** Um ciclo é quieto quando terminou sem promoção, ou com promoção que mudou menos
   de 3% das palavras, e não há tarefa aberta. Além disso, a maioria das avaliações do ciclo não pode
   dizer que o texto que ficou tem erro matemático, tem nota abaixo de 3 em `proof_completeness` ou é
   pior que a candidata recusada: nesses casos ainda existe melhoria conhecida a incorporar. As duas
   últimas condições vieram da primeira execução real, que deu como saturado um texto sem solução.
   Dois ciclos quietos seguidos (`--saturation-cycles`) declaram o texto saturado. Uma candidata
   reprovada em gate zera a contagem: não prova que o texto está completo.
6. **Ciclo de expansão.** No ciclo seguinte ao texto saturado trabalham S60 e S20; os outros
   departamentos ficam congelados. W61 propõe consultas curtas, o LOOP pesquisa, W62 escolhe os
   assuntos, o LOOP fica com os mais próximos e W63 os insere. Uma promoção cria uma base nova e os
   ciclos normais recomeçam. Sem promoção, o assunto é registrado e não volta. Depois de
   `--max-expansions` ciclos de expansão (padrão 2), um novo estado saturado encerra a run com
   `document_saturated`.
7. **Pesquisa pelo gateway.** A busca usa `POST /v1/search` do OmniRoute em `127.0.0.1:20128`, a mesma
   porta das inferências. O runner continua sem rota para fora. Saem só consultas de até 160 caracteres,
   sem e-mail, URL ou caminho e sem trecho longo do manuscrito. A resposta é congelada com hash, só
   aceita `https`, tem tamanho limitado e entra nos prompts como dado não confiável.
8. **Proximidade e citação.** A ordem dos resultados combina a posição no provedor e a semelhança
   léxica com o manuscrito. O W63 só insere texto: cada `match` precisa continuar inteiro dentro de
   `value`. Toda URL e todo `\bibitem` novo precisa vir da evidência congelada, com a entrada escrita
   pelo LOOP. A proposta do W63 é sempre técnica e só entra com as duas aprovações do S20.

9. **Explicação longa não descarta trabalho.** O item 3 do ADR-134 passa a cortar também `reason` em
   `technical_reviews` e `related_topics`, e `goal` e `acceptance` em `task_requests`. O veredito não é
   tocado. Na segunda execução real, uma aprovação correta do W22 foi recusada por ter 1095 caracteres
   em um limite de 1024, e com ela caiu a solução do W31.
10. **Aviso de candidata preferida.** Quando a maioria do júri prefere uma candidata que não foi
   promovida, os produtores do ciclo seguinte recebem as dimensões em que ela ficou pior, sem notas nem
   autoria, e as citações do júri. A regra de promoção é a mesma.

**O que não muda.** Júri cego, rubrica, gates, Pareto, STOP, orçamento, ordem de inferência, aprovação
do S20 e regra de promoção. Nenhum papel escreve challenger ou champion. Os papéis de extensão nunca
veem votos com autoria nem notas.

**Configuração.** `prepare --dynamic-tasks --related-research` liga os dois, separadamente; a API de
`prepare()` vem com ambos desligados. O terminal `loop-primer` vem com ambos ligados e aceita
`--no-dynamic-tasks` e `--no-related-research`. A escolha fica em `config/extensions.json` da
tentativa, com hash no plano, e a página de autorização informa que consultas curtas vão a buscadores
externos. O JSON de modelos aceita os seis papéis novos; sem eles, usa os modelos de W31 a W33.

**Custo aceito.** Um ciclo com base nova faz até duas chamadas a mais antes dos produtores, e cada
tarefa entregue a um papel fora do núcleo custa uma chamada. Um ciclo de expansão faz no máximo cinco
chamadas de worker.

**Limites conhecidos.** Trechos de buscador não são a fonte completa: a revisão do S20 confere o que o
texto afirma contra o trecho, não contra o artigo. "Saturado" quer dizer que este júri e estes modelos
não incorporaram mais nada, não que o texto esteja correto ou completo.

**Evidência.** Três execuções reais pelo OmniRoute em 2026-12-26, com o mesmo LaTeX de uma questão em
aberto (triângulos retângulos inteiros de perímetro 2520):

- `attempt-02ccb268`: primeira expansão real promovida, mas sobre um texto sem solução. Dela vieram as
  duas condições novas do item 5. Interrompida pelo operador no ciclo 6.
- `attempt-c3e282e8`: solução completa promovida no ciclo 1 e tarefas fechadas pelo W73 no ciclo 2. Dela
  veio o item 9. Interrompida pelo operador no ciclo 2.
- `attempt-3e849bb4`: completa e auditada, com `--saturation-cycles 1 --max-expansions 1`. Oito ciclos,
  cinco promoções: a solução no ciclo 1, a expansão do S60 no ciclo 3, com duas fontes de periódico, e
  ajustes nos ciclos 4 a 6, os dois primeiros com tarefas do S70. Encerrou com `document_saturated`.

As 12 ternas, a área máxima 272160 e as contagens novas da expansão foram conferidas por força bruta
fora do LOOP. Depois da última execução mudaram só o contrato do W63, para não citar no artigo a
pesquisa que o originou, e a entrada bibliográfica de fontes cujo título é o próprio endereço. Essas duas
mudanças têm teste offline, sem chamada real.
